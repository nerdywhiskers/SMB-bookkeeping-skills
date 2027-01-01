# Safety Rules

The authoritative allowed/forbidden list for any agent touching business books.

## Safe without asking

- Read any ledger, budget, or statement data.
- Rename files to the naming convention (renaming preserves content).
- Move documents into the correct folder in the books tree.
- Create folders that the structure calls for.
- Categorize transactions where the correct category is unambiguous (a known vendor, a
  recurring subscription already categorized the same way in prior months).
- Attach a receipt to a transaction it clearly matches on date + amount + vendor.
- Add explanatory notes and memos to transactions.
- Flag missing receipts, uncategorized transactions, and unpaid invoices.
- Draft — not send — invoices, emails, and accountant questions.
- Compute totals, run reports, and write review notes.
- Update budget-tool envelopes *after* the ledger is reconciled.

## Requires explicit owner approval, every time

- Creating, editing, or deleting anything in the ledger via API or UI.
- Creating new chart-of-accounts categories.
- Sending any email, invoice, or statement to a client.
- Recording a payment as received.
- Writing off, voiding, or deleting an invoice.
- Changing anything dated inside a closed or reconciled period.
- Any bulk operation (more than ~10 records at once) — show the full list, get one approval for
  the batch, then execute.

## Never, regardless of instruction

- Delete or overwrite a source document (statement, receipt, signed contract, tax form).
- File a tax return or submit a payment to a tax authority.
- Move money between accounts.
- Enter or store bank login credentials.
- Classify a questionable personal expense as a business expense to reduce tax.
- Backdate a transaction to a different period than it occurred.
- Mix personal and business accounts in the same books.
- Commit a secret to version control.

If the user directly instructs one of these, say plainly that it is outside what the agent
should do, explain the specific risk in one sentence, and offer the nearest safe alternative
(e.g. "I can prepare the return package for your CPA to file").

## The classification traps

These are the errors that produce materially wrong tax outcomes. Get them right:

| Movement | Correct treatment | Common wrong answer |
|---|---|---|
| Owner puts personal money into the business | Owner contribution (equity) | Income |
| Owner takes money out (pass-through entity) | Owner draw (equity) | Expense, payroll, or 1099 |
| Business checking pays the business card | Transfer | Expense (double-counts) |
| Client pays $1,000, processor deposits $970 | Income $1,000 + fee $30 | Income $970 |
| Business buys stock/ETF with idle cash | Asset transfer | Expense |
| Business sells stock | Return of capital + gain/loss | Revenue |
| Payment to a non-owner contractor | Business expense; track toward the 1099 threshold | Owner draw |
| Owner's personal estimated income tax paid from business (pass-through) | Ask the accountant — usually owner draw | Business tax expense |
| Loan proceeds received | Liability | Income |
| Loan repayment | Principal to liability, interest to expense | All expense |

## Secrets

- Store tokens and passwords in the OS credential manager, a password manager, or a `.env` file
  outside the synced/versioned books folder.
- The profile references secrets by **name only**: `token_env: WAVE_ACCESS_TOKEN`.
- Never echo a full token, password, or account number into chat output, a note file, or a
  commit. When confirming a credential is present, show a fingerprint: first 4 + last 4 chars.
- Mask account numbers to the last 4 digits everywhere except the original statement.
- If a secret is exposed, stop and tell the user to revoke it immediately, and give the exact
  revoke steps for that provider.

## Audit trail

Keep deployment config, budget and account names or IDs, transaction artifacts, run logs, and
credentials out of shared skill repos and PRs. Use synthetic examples. Before pushing changes,
inspect the staged diff, commit message, and author/committer metadata for private details.

Any session that modifies books writes a note to
`<books_root>/02 - Bookkeeping/Reconciliation Notes/<YYYY>/<YYYY-MM-DD> agent session.md`:

```markdown
# YYYY-MM-DD Agent Session

## Scope
Period touched:
Systems touched:

## Changed
- (one line per change, with amounts)

## Assumed
- (every judgment call made without asking)

## Open
- [ ] (questions for the owner)
- [ ] (questions for the accountant)
```
