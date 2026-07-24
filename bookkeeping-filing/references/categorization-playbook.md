# Categorization Playbook

Decision rules for coding transactions, ordered by how expensive the mistake is.

## The decision sequence

For every transaction, in this order — the first match wins:

```
1. Transfer between the business's own accounts?     → Transfer
2. Money between owner and business?                 → Equity (contribution / draw)
3. Loan proceeds or principal repayment?             → Liability
4. Client payment against an open invoice?           → Match to invoice
5. Refund or chargeback?                             → Reverse the original category
6. Same vendor categorized consistently before?      → Follow precedent
7. Clearly job-specific cost?                        → Cost of goods sold
8. Ordinary operating cost?                          → Operating expense
9. Anything else                                     → Safest bucket + note + flag
```

## Transfers — check first, always

Movements that are **not** income or expense:

- Business checking → business credit card (paying the card)
- Checking → savings, or into a tax-reserve account
- Checking → payment processor balance, or a processor payout to checking
- Checking → business brokerage
- Between two business accounts at different institutions

The classic double-count: the card *charges* are expenses, and the card *payment* is a
transfer. Coding both as expenses doubles every card expense in the P&L. If expenses look
roughly twice what the owner expects, this is the first thing to check.

Each transfer appears twice — once in each account's feed. Most ledgers can pair them; if not,
categorize one side and mark the other as the matching transfer, never as a second expense.

## Owner money — pass-through entities

| Direction | Category | Not |
|---|---|---|
| Owner → business | Owner contribution (equity) | Income, loan, sale |
| Business → owner | Owner draw (equity) | Expense, payroll, contractor, 1099 |
| Owner paid a business expense personally | Expense to correct category; repayment as reimbursement or contribution | Ignored |
| Business paid a personal expense | Owner draw | Business expense |

Draws don't reduce taxable income. An owner who takes nothing out still owes tax on profit;
one who takes everything out owes the same. This surprises people — say it plainly rather than
letting a wrong mental model persist.

**Corporations and S-corps are different.** Owner compensation is payroll (an expense, with
withholding obligations); distributions are equity; expense reimbursements are expenses. Three
different flows that all look identical in a bank feed. If the profile shows a corporate
election, do not categorize owner money without checking which flow it is.

## Payment processors

Client pays $1,000 → processor keeps $30 → $970 lands in checking.

Correct:
```
Income                 1,000.00
Payment processing fee    30.00  (expense)
Net to checking          970.00
```

Recording $970 of income understates revenue and silently discards a legitimate deduction. It
also breaks invoice matching, since the invoice was for $1,000.

Processors also batch: one $2,340 deposit can cover four invoices minus fees. Use the
processor's payout report — the bank feed alone can't be decomposed.

Refunds reduce income, not increase expense. Chargebacks reduce income and usually add a fee.

## Client payments

Always match to the invoice. Creating a separate income entry double-counts revenue and leaves
accounts receivable permanently overstated.

- Partial payment → apply against the invoice; the balance stays open.
- Deposit received before work → still income when received (cash basis). On accrual basis it
  may be a liability until earned; follow the profile's basis and the accountant's guidance.
- Overpayment → hold as a credit, don't quietly book extra income.
- Payment for an invoice you can't find → flag it. Do not invent an invoice.

## Contractors and vendors

Payment to a non-owner for business services is generally a business expense — job-specific
work to cost of goods sold, general help to operating expenses.

Track the cumulative annual total per vendor. Crossing the reporting threshold (US: $600)
creates a filing obligation, and the tax ID form should already be on file. Payment method
matters: card and platform payments may be reported by the processor instead. Accountant
question, not an agent decision.

Never categorize a contractor payment as an owner draw, or vice versa.

## Cost of goods sold vs operating expense

The test: **would this cost exist if that specific client job didn't?**

- Yes, it's job-specific → cost of goods sold. Contractor on the project, project-specific
  compute, assets licensed for one deliverable.
- No, it exists regardless → operating expense. The design tool subscription, the accountant,
  the website.

Splitting these is what makes gross margin per project visible. Miscoding blurs whether the
work is actually profitable. Be consistent — a category that moves between the two across
months makes trend comparison meaningless.

## Assets and liabilities

- **Equipment above the capitalization threshold** → fixed asset, depreciated. Below it →
  expense. Thresholds vary by jurisdiction and year; flag purchases above a few hundred for the
  accountant rather than deciding.
- **Loan received** → liability, not income. **Loan repayment** → principal against the
  liability, interest to expense. Coding a whole payment to expense overstates deductions.
- **Security deposits and prepayments** → asset until consumed.
- **Investment purchases** → asset conversion, not expense. Sales return capital plus a
  gain/loss; only the gain/loss and any dividends or interest are income.
- **Sales tax collected** → a liability owed to the authority, not revenue.

## Things that look like income but aren't

Owner contributions · loan proceeds · transfers between own accounts · expense refunds ·
client reimbursements of pass-through costs (unless the profile says to gross them up) ·
credit card cashback (usually reduces expense) · security deposits returned.

## Things that look like expenses but aren't

Card payments · owner draws · transfers to savings or brokerage · loan principal · purchases of
capitalized assets · personal spending (draw) · owner's personal income tax paid from the
business account (usually a draw — accountant question).

## Personal spending found in business books

It happens. Don't hide it and don't deduct it.

1. Categorize it as an owner draw (pass-through) or a shareholder receivable (corporation —
   accountant question).
2. Note what it actually was.
3. Mention it in the summary once, factually, without lecturing.
4. If it's frequent, the real fix is a separate card, not better categorization.

## Notes worth writing

| Weak | Useful |
|---|---|
| Software | Cloud GPU credits — Acme prototype render, week of 7/14 |
| Travel | Flight to Portland — Acme on-site kickoff 7/22 |
| Meals | Lunch with J. Rivera (Acme) — scope discussion for phase 2 |
| Contractor | R. Chen — 12 hrs animation, Acme deliverable 3 |
| Refund | Partial refund of 6/02 Adobe charge — duplicate seat |

The test: will this note answer "what was this for?" in two years, to someone who wasn't there?
