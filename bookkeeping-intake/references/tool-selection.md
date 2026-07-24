# Tool Selection

Two decisions: what the ledger is, and whether a budgeting layer is worth it. Get the ledger
right; the budget layer is optional and frequently skipped for good reason.

## Ledger (pick exactly one — it is the source of truth)

| Tool | Fits | Cost | Agent access | Watch out |
|---|---|---|---|---|
| **Wave** | Solo service businesses, freelancers, simple LLCs | Free core; paid bank-feed and payments tiers vary by region | GraphQL API — see `bookkeeping-wave-api` | Public API is narrower than the web app; some reads are UI-only. US/Canada focus. |
| **QuickBooks Online** | Anything an accountant will touch; growth businesses | Paid, tiered | Mature REST API, OAuth2 | Overkill and overpriced for a one-person service business |
| **Xero** | Same as QBO; stronger outside the US | Paid | Good REST API | Bank feed availability varies by country |
| **GnuCash** | Local, free, no cloud, full double-entry | Free | Local file; no service API | Desktop only; no bank feed; manual import |
| **beancount / hledger** | Technical owners who want plain-text books in git | Free | Text files — trivially scriptable, best agent story of all | Steep learning curve; accountants usually want an export |
| **Spreadsheet** | Pre-revenue or <10 transactions/month | Free | Direct file access | Stops scaling fast; no reconciliation discipline. Fine as a start, plan the exit. |

Selection heuristics:

- **Does the accountant have a preference?** That wins. Fighting the accountant's tooling costs
  more than any feature difference.
- **Under ~30 transactions/month and no invoicing?** A spreadsheet or plain-text ledger is
  honestly fine. Don't sell complexity.
- **Invoices clients and wants to get paid online?** Wave or QuickBooks/Xero.
- **Payroll needed?** Neither the agent nor a free tool should run payroll. Use a payroll
  provider, and record its summary journal entries in the ledger.
- **Inventory, multi-currency, or multi-entity?** QuickBooks/Xero tier.
- **Values local-only data and has technical comfort?** beancount/hledger — and the agent
  becomes dramatically more useful, since the books are text.

Never run two ledgers. Migrating is a one-time cost; maintaining two is permanent.

## Budget layer (optional)

A budgeting tool answers "can I spend this?" The ledger answers "what happened?" They are
different questions, and the budget tool is **never** accounting truth.

| Tool | Notes |
|---|---|
| **Actual Budget** | Free, open source, local-first, envelope method, Node API and SQLite storage — scriptable. See `bookkeeping-reconcile/references/actual-budget.md`. |
| **YNAB** | Paid, polished, strong habit design, API available |
| **Spreadsheet** | Perfectly adequate for 6–8 envelopes |
| **None** | The right answer if the ledger isn't reconciling yet |

Recommend a budget layer only when there is a specific cash problem it solves:

- Tax money gets spent before it's owed → tax reserve envelope
- Annual costs arrive as surprises → sinking funds for compliance fees, insurance, renewals
- No sense of runway → operating buffer target
- Owner pay is erratic → owner-pay envelope

If the user is already behind on the ledger, say so and defer the budget tool. Two neglected
systems are worse than one maintained one.

Envelope set that covers most small businesses:

```
Tax Reserve · Owner Pay · Operating Buffer · Software & Tools · Contractors
Professional Services · Marketing · Annual Fees & Compliance · Project Costs
```

Keep envelopes coarse and aligned with ledger categories at the group level — not
account-for-account, which just creates two things to maintain.

## Supporting tools

- **Document storage** — one root folder, synced and backed up. Any provider. Consistency of
  structure matters more than which one.
- **Receipt capture** — whatever gets used: the ledger's mobile app, a photo folder, or an
  email-forward address. The best system is the one that survives a busy week.
- **Password manager** — for the API tokens the agent will reference. Required before any API
  setup.
- **Version control on the books folder** — good for plain-text ledgers, but only with a proper
  ignore file. Statements and receipts contain account numbers; never push them to a public
  remote.
