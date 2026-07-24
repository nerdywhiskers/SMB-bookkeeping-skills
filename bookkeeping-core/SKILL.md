---
name: bookkeeping-core
description: Shared foundation for all small-business bookkeeping work — the source-of-truth hierarchy, the safety rules that prevent an agent from corrupting real financial records, the bookkeeping-profile.yml config schema every other bookkeeping skill reads, and a glossary. Load this first whenever a task touches business books, ledgers, accounting, invoices, receipts, reconciliation, chart of accounts, or tax-prep records — then route to the specific skill for the job.
---

# Bookkeeping Core

Operational guidance for keeping a small business's books clean. **Not tax or legal advice.**
A CPA or licensed accountant is the final authority on tax treatment, entity questions, and
deduction decisions. When something is uncertain, the correct output is a logged question for
the accountant — never a confident guess written into the books.

## The four rules that matter most

1. **Records are evidence, not scratch space.** Never delete, overwrite, or edit a source
   document (statement, receipt, invoice, signed contract). Add, annotate, and rename — do not
   destroy. A closed or reconciled period is frozen; changing it silently invalidates every
   report already handed to an accountant.
2. **Read before you write.** Every ledger API supports reading. Do a read-only pass first,
   show the user what you found, and get explicit approval before any create/update/delete.
3. **Uncertainty gets flagged, not resolved.** If a transaction's business purpose,
   deductibility, or category is unclear, categorize it to the safest existing bucket, attach a
   note, and add it to the accountant question list. Do not invent an aggressive treatment.
4. **The agent never files or pays.** Do not submit tax forms, initiate payments to tax
   authorities, transfer money, or send anything to a client without explicit per-action
   approval from the owner.

## Source-of-truth hierarchy

When two records disagree, the higher one wins:

| Rank | Source | Authority |
|---|---|---|
| 1 | Bank / card / processor / brokerage statements | Cash reality. Always wins. |
| 2 | The ledger (Wave, QuickBooks, Xero, GnuCash, beancount…) | Official books; what the accountant files from. |
| 3 | Signed contracts, SOWs, issued invoices | What was agreed and billed. |
| 4 | Receipts and vendor documents | Expense substantiation. |
| 5 | Budget tool (Actual Budget, YNAB, spreadsheets) | Cash *plan* only. Never accounting truth. |
| 6 | Notes, chats, memory | Context. Never evidence. |

Corollary: if the budget tool and the ledger disagree, fix the budget tool. If the ledger and a
bank statement disagree, the ledger is wrong until proven otherwise.

## Skill routing

| The user wants to… | Use |
|---|---|
| Figure out what they need; first conversation; no profile exists yet | `bookkeeping-intake` |
| Create the folder tree, chart of accounts, install/choose tools | `bookkeeping-setup` |
| File a receipt/statement/invoice, name a document, categorize transactions | `bookkeeping-filing` |
| Monthly close, reconcile to statements, read P&L / balance sheet, budget envelopes | `bookkeeping-reconcile` |
| Connect to Wave, query or create records via the Wave API | `bookkeeping-wave-api` |
| Email an invoice, statement, or monthly summary to the owner or a client | `bookkeeping-email` |

If no `bookkeeping-profile.yml` exists yet, run `bookkeeping-intake` first regardless of what
was asked — every other skill depends on it.

## The profile: `bookkeeping-profile.yml`

One config file is the shared memory for all bookkeeping skills. It lives at the root of the
books folder. Read it at the start of any bookkeeping task; if a needed field is missing, ask
the user and write it back rather than assuming.

Full field reference: `references/profile-schema.md`.

**Secrets never go in the profile.** API tokens, SMTP passwords, and bank credentials live in
the OS credential store or a `.env` file that is gitignored and referenced by *name* only. See
`references/safety-rules.md`.

## Working method

For any bookkeeping request:

1. **Locate the profile.** Look for `bookkeeping-profile.yml` at the path the user names, in
   the current directory, or in a `Business Admin/`-style folder. No profile → intake.
2. **Restate scope before acting.** "I'm going to categorize 34 July transactions and attach 12
   receipts; I will not change anything before July 1." One sentence. Then act.
3. **Batch questions.** Collect uncertainties as you work and ask once at the end, not one
   interruption per transaction.
4. **Leave a trail.** Every session that changes anything writes a dated note into the
   reconciliation-notes folder: what changed, what was assumed, what is still open.
5. **Report honestly.** If reconciliation failed by $12.40, say so with the number. Never round
   a discrepancy away or describe an incomplete close as done.

## Glossary and detailed rules

- `references/glossary.md` — accounts, chart of accounts, reconciliation, AR/AP, cash vs
  accrual, owner draw vs contribution vs payroll, and the distinctions agents most often get
  wrong.
- `references/safety-rules.md` — the full allowed/forbidden action list, secret handling, and
  approval boundaries.
- `references/profile-schema.md` — the config schema every skill reads.
