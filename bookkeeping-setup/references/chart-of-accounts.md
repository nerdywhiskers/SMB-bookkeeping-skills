# Chart of Accounts

A starter set to cut down from, not a target to build up to. Aim for 15–25 accounts in a small
service business. Every category that isn't obviously distinct becomes a coin flip at
categorization time.

Account names below are generic; match the accountant's preferred naming if they have one.

## Income

- Services income (split by line only if the owner would act on the split)
- Product / licensing income
- Recurring / retainer income
- Reimbursed expenses — only if clients reimburse pass-through costs
- Interest income
- Other income

**Do not** put owner contributions, loan proceeds, transfers, or refunds of expenses here.

## Cost of goods sold / direct costs

Costs that exist only because a specific client job exists. Splitting these from operating
expenses is what makes gross margin per project visible — the single most useful number for a
service business.

- Contractor / subcontractor labor
- Project software, compute, or hosting
- Client-specific assets, licenses, or stock media
- Materials / inventory purchases
- Payment processing fees
- Shipping and delivery

If nothing is genuinely job-specific, skip this section entirely rather than forcing it.

## Operating expenses

- Software subscriptions
- Cloud hosting / infrastructure
- Advertising and marketing
- Website and domains
- Professional services (accounting, legal, consulting)
- Insurance
- Office supplies
- Equipment and small tools — see the capitalization note below
- Rent / workspace
- Utilities, phone, internet
- Travel
- Meals — keep separate from travel; deductibility rules differ
- Education and training
- Dues and subscriptions (professional memberships)
- Bank and merchant fees
- Repairs and maintenance
- Postage and shipping
- Taxes and licenses (entity-level fees, permits — **not** the owner's income tax)
- Miscellaneous / uncategorized — a holding pen that should be near zero at close

## Payroll — only if employees or an S-corp election exist

- Wages and salaries
- Employer payroll taxes
- Employee benefits
- Payroll service fees

If none of these apply, leave them out entirely. Their presence invites miscategorizing owner
draws as wages.

## Equity

Pass-through entities (sole proprietor, LLC):
- Owner contribution
- Owner draw
- Retained earnings / owner equity

Multi-member: one contribution and one draw account **per member**. Pooling them makes capital
accounts unreconstructable at year end.

Corporations: common stock, additional paid-in capital, retained earnings, distributions.

## Assets

- Business checking
- Business savings / tax reserve
- Accounts receivable (accrual basis)
- Undeposited funds / payment processor clearing
- Prepaid expenses
- Fixed assets (equipment, computers) + accumulated depreciation
- Business brokerage / investments, if any

## Liabilities

- Business credit card (one account per card)
- Accounts payable (accrual basis)
- Loans payable — principal only; interest is an expense
- Sales tax payable, if collecting
- Payroll liabilities, if applicable

## The judgment calls

**Capitalize or expense?** Equipment expected to last beyond the year may need to be
capitalized and depreciated rather than deducted immediately. Thresholds and elections vary by
jurisdiction and year. Flag purchases above a few hundred dollars for the accountant instead of
deciding.

**Mixed personal/business use** — home office, phone, internet, vehicle, personal laptop. These
have specific substantiation rules and are a common audit focus. Record the full amount to a
clearly-named account and let the accountant apply the allocation. Do not apply a percentage
yourself.

**Owner's income tax paid from the business account** (pass-through entity). This is usually
*not* a business expense — it's the owner's personal tax, typically recorded as a draw. Always
an accountant question; put it in `open_questions.accountant`.

**Meals and entertainment** — deductibility percentages differ between the two and change with
legislation. Keep them in separate accounts so the accountant can apply current rules, and
record who attended and the business purpose on the transaction.

## Maintenance

- Add an account when a real transaction genuinely doesn't fit — never speculatively.
- Merge accounts that consistently get fewer than ~3 transactions a year.
- Never delete an account with history; archive or deactivate it so past reports stay valid.
- Renaming is safe and preserves history. Renaming beats creating a near-duplicate.
- Review the chart once a year, at close, not continuously.
