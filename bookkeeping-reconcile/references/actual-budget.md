# Actual Budget

Actual is an envelope budgeting tool: every dollar of real cash gets assigned to a category, and
you can only spend what's assigned. Local-first, open source, with an optional sync server.

**Actual is a cash plan, never the books.** It answers "can I spend this?" The ledger answers
"what happened?" When they disagree about what a transaction *means*, the ledger wins and
Actual gets adjusted. Never reverse that, and never hand an accountant an Actual export as
accounting records.

The same principles apply to YNAB or any envelope tool — only the API differs.

## Envelope set for a small business

Coarse. Aligned with ledger category *groups*, not individual accounts — matching
account-for-account just creates two things to maintain.

| Envelope | Funds |
|---|---|
| Tax Reserve | The single most important one. Fund from every client payment, before anything else. |
| Owner Pay | Smooths irregular income into predictable draws |
| Operating Buffer | Target: 1–3 months of operating expenses |
| Software & Tools | Subscriptions; the category that creeps |
| Contractors | Committed project labor |
| Professional Services | Accountant, legal |
| Marketing | |
| Annual Fees & Compliance | Sinking fund — entity taxes, licenses, insurance, renewals. Divide the annual total by 12 and fund monthly so the bill is never a surprise. |
| Project Costs | Job-specific pass-through costs |

Sinking funds for annual costs are where a budget tool earns its keep for a small business —
the compliance bill that arrives once a year is the one that hurts.

## Monthly workflow

Order matters. The ledger reconciles first; Actual reflects it.

1. Reconcile the ledger against statements (`references/reconciliation.md`).
2. Import or sync the same bank transactions into Actual.
3. Reconcile Actual's account balances to the same statements. Actual's balances must match the
   bank exactly, same as the ledger — an envelope plan built on wrong balances is fiction.
4. Assign the month's income to envelopes. Tax Reserve first.
5. Cover any overspending — Actual will show negative categories. Move money from another
   envelope explicitly rather than leaving it negative.
6. Check Tax Reserve against the target from `policies.tax_reserve_pct`.
7. Check upcoming compliance-calendar items against their sinking funds.
8. Export or note the month's envelope balances into
   `02 - Bookkeeping/Budget Exports/YYYY/`.

**Categories in Actual are not tax categories.** They exist for spending decisions. Never derive
a deduction or a tax figure from Actual.

## Access paths

Three options, in order of preference.

### 1. Node API (`@actual-app/api`)

Node-only; there is no Python client. Install per
`bookkeeping-setup/references/dependencies.md`.

```js
const api = require('@actual-app/api');

await api.init({
  dataDir: '/path/to/actual-data',   // local cache directory
  serverURL: process.env.ACTUAL_SERVER_URL,  // omit for local-only budgets
  password: process.env.ACTUAL_PASSWORD,
});

// With a sync server: pull the budget down by its sync ID.
await api.downloadBudget(process.env.ACTUAL_SYNC_ID);
// Local-only: open a budget already in dataDir.
// await api.loadBudget('<budget-id>');

const accounts   = await api.getAccounts();
const categories = await api.getCategories();
const txns       = await api.getTransactions(accountId, '2026-07-01', '2026-07-31');
const month      = await api.getBudgetMonth('2026-07');

await api.shutdown();   // always — it holds a lock on dataDir
```

Two things that cause most bugs:

- **Amounts are integers in cents.** `-4200` is an expense of $42.00. Format for display,
  compute in integers, and never let a float into an amount.
- **Dates are `YYYY-MM-DD` strings**, not Date objects.

Writing (`addTransactions`, `importTransactions`, `setBudgetAmount`) is a mutation — it needs
owner approval like any ledger write, and `importTransactions` deduplicates while
`addTransactions` does not.

**Verify method names against the installed version** rather than trusting this file — Actual's
API has changed across releases. `ls node_modules/@actual-app/api/@types/` or read the package's
own docs before writing a script against it.

### 2. CSV export (no Node required)

Actual exports transactions and budget data as CSV from the UI. For a monthly review this is
often enough, and it has no dependency footprint. Export into
`02 - Bookkeeping/Budget Exports/YYYY/` and read from there.

Prefer this when the task is read-only. It's less to install, less to break.

### 3. Direct SQLite read — last resort

Actual stores its budget in SQLite under the data directory. It can be read with Python's
`sqlite3` for analysis.

**Read-only, always.** Open with `file:...?mode=ro` in URI mode. Writing to the database behind
Actual's back corrupts sync state and can lose data — the schema is an internal detail with no
compatibility guarantee, and Actual's sync layer will not know what you did.

Close Actual before reading to avoid lock contention, and treat any schema you discover as
version-specific.

## Diagnose a stale or partial bank refresh

- The title-bar refresh syncs budget data with the Actual server; it does not fetch bank data. Use **All Accounts → Bank Sync** or the linked account's **Bank Sync** action for a bank pull. A healthy device sync or an empty export does not prove the bank feed is current.
- Check the exact active budget and account. Compare the account's server-side `last_sync` and `bank_sync_status` before and after a refresh, using a fresh server read. A successful pull requires an advanced timestamp and `ok`; even that does not prove statement coverage.
- On a partial run, report how many accounts verified and how many did not. For `attention-required` or `reauth-required`, have the owner inspect the flagged connection in Actual or SimpleFIN; do not auto-relink or keep retrying. After recovery, compare statements since the last successful refresh and fill any gaps separately.

## Schedule Actual-only refresh and ledger export separately

- Scope an Actual-only batch to one explicitly approved budget. Inventory open, linked accounts before pulling. Use a version-pinned client and send an explicit, nonempty account list to the batch handler. Keep Wave credentials and ledger calls out of this job. Stagger jobs sharing an Actual server and use a shared local lock.
- Keep successfully refreshed accounts on a partial run, but return nonzero if any account failed or could not be verified. Persist private aggregate status; keep successful runs quiet. Verify schedule, timezone, run history, and private failure delivery separately; queueing an alert is not delivery. Keep the job enabled when it still refreshes healthy accounts unless the owner asks to pause it.
- For business imports, use the [headless Actual → Wave preflight](../../bookkeeping-wave-api/scripts/actual-wave-preflight.md). Verify the bank refresh before treating zero pending rows as a successful no-op. Dry-run missed dates and compare with statements and Wave before an approved backfill.

## Reconciling Actual against the ledger

Once a month, after both are updated:

| Check | Expected |
|---|---|
| Account balances | Actual == ledger == statement, for each account |
| Total business cash | Sum of Actual account balances == sum of ledger cash accounts |
| Sum of envelope balances | == total cash available (nothing unassigned or double-assigned) |
| Category totals | Broadly consistent with ledger category groups |

Category totals will not match exactly — Actual's categories are coarser, and transfers,
owner draws, and accruals are treated differently by design. Account *balances* must match
exactly; category totals only need to be explainable.

If they diverge and can't be explained, the ledger is correct. Fix Actual.

## When to drop it

If maintaining Actual causes avoidance of the ledger, stop using Actual. A clean reconciled
ledger with no budget tool beats a neglected pair. Say this plainly if the user is behind on
both — adding envelope discipline to books that don't reconcile is solving the wrong problem.
