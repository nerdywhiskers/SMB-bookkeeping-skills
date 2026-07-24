# `bookkeeping-profile.yml` Schema

Lives at `<books_root>/bookkeeping-profile.yml`. Written by `bookkeeping-intake`, read by every
other bookkeeping skill. Plain YAML so any agent or script can parse it without a dependency.

Rules:
- Unknown fields are preserved, never dropped on rewrite.
- Fields the user hasn't answered are present with `null`, not omitted — an explicit `null`
  means "not yet asked", a missing key means the schema version is older.
- No secrets. Ever. Only `*_env` names pointing at environment variables.

```yaml
version: 1
updated: 2026-07-23            # date of last edit to this file

business:
  legal_name: null             # exact name on formation documents
  dba: null                    # trading name, if different
  entity_type: null            # sole-proprietor | single-member-llc | multi-member-llc
                               # | s-corp | c-corp | partnership | nonprofit | other
  tax_classification: null     # e.g. disregarded-entity, s-corp-election, 1120, 990
  ein_on_file: null            # true | false | not-applicable
  formed_on: null              # YYYY-MM-DD
  fiscal_year_end: "12-31"     # MM-DD
  accounting_basis: null       # cash | accrual  (confirm with accountant)
  jurisdictions:               # every place with a filing or tax obligation
    country: null              # e.g. US
    state: null                # e.g. CA
    city: null                 # e.g. Los Angeles
    other: []                  # additional registrations
  industry: null               # short phrase; drives chart-of-accounts suggestions
  revenue_model: []            # services | retainer | products | saas | licensing | grants ...
  headcount:
    owners: 1
    employees: 0               # payroll obligations exist if > 0
    contractors: 0

books:
  root: null                   # absolute path to the books folder
  currency: USD
  first_book_year: null        # YYYY — earliest period with records
  closed_through: null         # YYYY-MM — do not modify on or before this month
  storage: local               # local | google-drive | dropbox | onedrive | git

systems:
  ledger:                      # the accounting source of truth
    tool: null                 # wave | quickbooks | xero | gnucash | beancount | hledger
                               # | spreadsheet | none
    role: source-of-truth
    api:
      enabled: false
      token_env: null          # e.g. WAVE_ACCESS_TOKEN
      business_id_env: null    # e.g. WAVE_BUSINESS_ID
  budget:                      # optional cash-planning layer
    tool: null                 # actual-budget | ynab | spreadsheet | none
    role: cash-plan-only
    data_path: null            # local Actual data dir, or sync-server URL
    password_env: null
  receipts:
    capture: null              # ledger-app | photo-to-folder | email-forward
  email:
    enabled: false
    provider: null             # gmail | outlook | smtp | ledger-native
    from_address: null
    smtp_host: null
    smtp_port: 587
    username_env: null
    password_env: null
    require_approval: true     # never send without per-message confirmation

accounts:                      # every account whose activity belongs in the books
  - id: null                   # short slug used in filenames, e.g. checking-1234
    kind: null                 # bank | credit-card | processor | loan | brokerage | cash
    institution: null
    last4: null                # never store the full number
    in_ledger: true            # is it connected/imported to the ledger?
    reconcile: monthly         # monthly | quarterly | never
    statement_day: null        # day of month statements are available

policies:
  tax_reserve_pct: null        # % of profit or receipts set aside; accountant sets the number
  contractor_reporting_threshold: 600   # US 1099-NEC default; adjust per jurisdiction
  receipt_retention_years: 7
  receipt_required_above: 0    # amount above which a receipt is mandatory; 0 = always
  close_deadline_day: 15       # target day of the following month to finish the close
  approval_required:           # actions the agent must never take unattended
    - ledger-write
    - send-email
    - new-category
    - anything-in-closed-period

contacts:
  owner:
    name: null
    email: null
  accountant:
    name: null
    email: null
    has_ledger_access: false
  bookkeeper:
    name: null
    email: null

compliance_calendar:           # recurring obligations; intake seeds, setup expands
  - name: null                 # e.g. "State LLC annual tax"
    due: null                  # MM-DD or "quarterly"
    amount: null
    authority: null
    notes: null

open_questions:                # accumulates across sessions; cleared when answered
  accountant: []
  owner: []
```

## Reading it defensively

```python
import yaml, pathlib
p = pathlib.Path(root) / "bookkeeping-profile.yml"
profile = yaml.safe_load(p.read_text(encoding="utf-8")) if p.exists() else None
```

If `yaml` is unavailable, the file is simple enough to read as text — but prefer installing
`pyyaml` over hand-parsing.

Before using a value, check it is not `None`. A `None` on a field the task needs is a prompt to
ask the user, then write the answer back so it is never asked twice.
