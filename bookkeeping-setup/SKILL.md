---
name: bookkeeping-setup
description: Build a small business's bookkeeping system from scratch — create the folder structure for statements, receipts, invoices, contracts and tax documents; design a chart of accounts; check for and install missing tools and dependencies; and seed templates and a compliance calendar. Use when setting up books for a new business, reorganizing a messy records folder, migrating between accounting tools, or starting a new fiscal year.
---

# Bookkeeping Setup

Turns a profile into a working system: folders on disk, a chart of accounts in the ledger,
the tools installed, and the templates that keep it consistent.

Prerequisites: `bookkeeping-core` loaded, and a `bookkeeping-profile.yml` (run
`bookkeeping-intake` if there isn't one).

## Order of operations

Do these in order. Each depends on the one before.

1. **Separate accounts exist?** If business and personal money are still mixed, stop and say
   so. Every step below produces less value until this is fixed. Setting up folders around
   commingled accounts just organizes a problem.
2. **Folder structure** — cheap, reversible, immediately useful. Do it first.
3. **Tool and dependency check** — see what's installed before recommending anything.
4. **Ledger configuration** — business profile, connected accounts, chart of accounts.
5. **Templates** — invoice terms, naming rules, monthly checklist.
6. **Compliance calendar** — the deadlines nobody bills you for.
7. **Budget layer** — last, and only if warranted.

## 1. Folder structure

Run the scaffolder rather than creating folders by hand:

```bash
python scripts/scaffold_books.py --root "<books_root>" --year 2026
```

Flags: `--dry-run` to preview (do this first and show the user), `--profile <path>` to read the
root and year from the profile, `--minimal` for a flat structure suited to a sole proprietor
with few documents, `--year` repeated or `--add-year` to extend into a new fiscal year.

The script never deletes or overwrites — it only creates what's missing, and reports what
already existed.

The full tree and the reasoning behind each folder is in `references/folder-structure.md`.
Adapt it to the entity: a sole proprietor doesn't need an entity-formation folder; a nonprofit
needs restricted-funds separation; a multi-member LLC needs per-member capital account records.

**Migrating an existing mess:** create the new tree alongside the old folder, then *copy*
documents in (never move-and-hope) using `bookkeeping-filing` for naming. Keep the original
folder untouched until the user confirms the new one is complete. Renaming is safe; deleting is
not, and is not the agent's call.

## 2. Tools and dependencies

Check what exists before suggesting installs. Report findings as a short table, and only
recommend what the profile's tooling actually requires.

```bash
python --version        # 3.9+ for the scripts in these skills
python -c "import yaml" # pyyaml, for reading the profile
node --version          # 18+, only if using the Actual Budget API
git --version           # optional; only for plain-text ledgers
```

Install commands by platform, and what each dependency is actually for:
`references/dependencies.md`.

Rules for installing:
- **Ask before installing anything.** Show the exact command and what it does.
- Prefer a virtual environment for Python packages over a global install.
- Never install a paid tool, create an account, or start a trial on the user's behalf.
- If a dependency is only needed for an optional feature, say that — don't present it as
  required.

## 3. Ledger configuration

Steps are tool-specific, but the checklist is universal:

- [ ] Business profile matches the legal name on formation documents exactly
- [ ] Fiscal year end and accounting basis set to match the profile
- [ ] **Only business accounts connected.** A connected personal account pollutes the books
      permanently and is tedious to unwind.
- [ ] Chart of accounts set (below)
- [ ] Opening balances entered as of the start date, and reconciled to a statement
- [ ] Invoice template carries legal name, address, tax ID where required, and payment terms
- [ ] Accountant invited with appropriate access, if they want it

For Wave specifically, including API setup: `bookkeeping-wave-api`.

## 4. Chart of accounts

Start from the starter set in `references/chart-of-accounts.md` and cut it down. The most common
setup mistake is too many categories: every one that isn't obviously distinct becomes a coin
flip at categorization time, and coin flips make reports meaningless.

Principles:
- Roughly 15–25 accounts for a small service business.
- A category earns its place if the owner would make a different decision seeing it split out,
  or if the accountant needs it separated for the return.
- Add categories when a real transaction doesn't fit — not in advance, speculatively.
- Match the accountant's preferences where they've expressed any.
- Never delete an account that has history; archive it.

Present the proposed chart to the user for approval before creating anything in the ledger.
Creating categories is a `ledger-write` action.

## 5. Templates

Copy from `assets/` into `<books_root>/08 - Templates/`, filling in values from the profile:

- `naming-rules.md` — the file naming convention, so future documents stay sortable
- `monthly-checklist.md` — the close checklist
- `invoice-terms.md` — standard payment terms and the invoice number scheme
- `accountant-questions.md` — running list, appended to all year
- `client-folder-template/` — the per-project folder skeleton

## 6. Compliance calendar

Write into `compliance_calendar` in the profile every recurring obligation the entity and its
jurisdictions create: annual reports, franchise or entity taxes, business licenses, estimated
tax dates, contractor information returns, insurance renewals, registered agent fees.

**Deadlines and amounts change.** Do not state a due date or dollar amount as current fact from
memory — look it up on the authority's site, cite the source, and note the date checked. Where
unverified, write the item with `amount: null` and a note to confirm. A confidently wrong
deadline is worse than a flagged unknown.

## 7. Budget layer

Only if `systems.budget.tool` is set and the ledger is already reconciling. Setup lives in
`bookkeeping-reconcile/references/actual-budget.md`.

## Finishing

Write a setup summary into `<books_root>/02 - Bookkeeping/Reconciliation Notes/<year>/` listing
what was created, what was skipped, what still needs the owner (opening balances, account
connections, accountant access), and the open questions. Then name the next step — usually
`bookkeeping-filing` to load in existing documents, or `bookkeeping-reconcile` for the first
close.
