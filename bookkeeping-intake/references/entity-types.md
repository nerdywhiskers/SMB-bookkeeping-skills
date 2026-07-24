# Entity Types and What They Change

US-centric where it names specific forms; the structural logic applies broadly, but always
confirm the local equivalent. Entity choice is a legal and tax decision — an agent records it,
never recommends changing it.

## Sole proprietor / unincorporated

- No separate legal entity. Profit flows to the owner's personal return (US: Schedule C).
- No owner payroll; money taken out is a draw with no bookkeeping consequence beyond equity.
- **Books still matter.** Separate accounts are strongly advised even without a legal
  requirement, purely so income and expenses are provable.
- Simplest possible chart of accounts. Cash basis.

## Single-member LLC (default tax treatment)

- Legally separate, but by default taxed like a sole proprietorship (US: disregarded entity).
- Same draw/contribution model. Owner draw is **not** payroll and **not** contractor income.
- Commingling funds is the classic way to undermine liability protection. Separate accounts
  aren't optional in practice.
- Adds entity-level obligations: annual reports, franchise/annual taxes, registered agent,
  local business licenses. These belong in `compliance_calendar` — they're easy to forget
  because no one invoices for them.

## Multi-member LLC / partnership

- Files its own information return (US: 1065) and issues per-partner statements (K-1).
- Requires **capital accounts per member** — contributions, draws, and allocated profit tracked
  separately for each owner. A single "owner draw" account is wrong here.
- Profit allocation follows the operating agreement, which may not match ownership percentage.
  Never infer the split; read the agreement or ask.
- Meaningfully more complex. Recommend an accountant for the return.

## S-corp election (LLC or corporation)

- The owner-operator **must** take reasonable compensation as W-2 payroll. Payroll means
  withholding, deposits, and quarterly/annual filings with penalties for lateness.
- Books now distinguish three flows: payroll (expense), distributions (equity), and expense
  reimbursements (expense) — all of which look like "money to the owner" in a bank feed and
  must not be collapsed together.
- Accountable-plan reimbursements (home office, mileage) need documented policy and receipts.
- If the profile says s-corp: use a payroll provider, and treat payroll categorization as
  accountant-reviewed rather than agent-decided.

## C-corp

- Separate taxpayer; files its own return and pays its own tax.
- Owner compensation is payroll. Dividends are a distinct, separately-taxed flow.
- Retained earnings, and often accrual basis. Beyond generic small-business bookkeeping —
  scope the agent to document handling and reporting, not classification.

## Nonprofit

- Fund accounting: restricted vs unrestricted funds must be tracked separately, and restricted
  funds cannot be spent on general operations.
- Revenue types (contributions, grants, program revenue) are reported differently.
- Annual information return (US: 990) and often a state charity registration.
- Standard for-profit chart of accounts does not fit. Do not force it.

## Triggers that change the answer mid-year

Watch for these in conversation and flag them:

| Event | Consequence |
|---|---|
| First employee hired | Payroll registration, withholding, workers' comp, new filings |
| First contractor paid | Collect the tax ID form now; track annual total toward the reporting threshold |
| Operating in a second state/country | Possible registration and tax nexus |
| Revenue crosses a threshold | May trigger additional fees, accrual basis, or an S-corp conversation |
| Selling physical or digital products | Sales tax / VAT analysis, possibly inventory |
| Taking investment or a loan | Balance-sheet accounts, and equity structure questions |
| Adding a second owner | Entity classification changes; capital accounts required |

Each of these belongs in `open_questions.accountant`, not in an agent's judgment.
