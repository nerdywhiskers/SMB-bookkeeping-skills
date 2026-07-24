# Bookkeeping Skills

A portable set of seven skills for small-business accounting. Generic across entity types,
jurisdictions, and tools — configured per business by a single `bookkeeping-profile.yml`.

Not tax or legal advice. Every skill defers tax treatment to a qualified accountant.

## The skills

| Skill | Does |
|---|---|
| `bookkeeping-core` | Shared foundation — safety rules, source-of-truth hierarchy, profile schema, glossary. Load first. |
| `bookkeeping-intake` | Interviews the owner, determines what they need, writes the profile |
| `bookkeeping-setup` | Folder structure, chart of accounts, dependency install, templates, compliance calendar |
| `bookkeeping-filing` | Files documents, categorizes transactions, matches payments, tracks contractors |
| `bookkeeping-reconcile` | Monthly/year-end close, reconciliation, report reading, budget tools, accountant handoff |
| `bookkeeping-wave-api` | Wave GraphQL — token setup and a working CLI client |
| `bookkeeping-email` | Optional. Draft-then-approve outbound email |

Typical flow: `intake → setup → filing → reconcile`, with `wave-api` and `email` used as
needed.

## Portability/Install

Each skill folder is self-contained: `SKILL.md` with `name` and `description` frontmatter, plus
`references/`, `assets/`, and `scripts/`.

- **Claude Code** — `~/.claude/skills/` (global) or `<project>/.claude/skills/`
- **Other agent frameworks** — copy the folders wherever skills or instruction files live; the
  `SKILL.md` body is plain Markdown. Or just point your agent to this repo and ask them to install:
  `https://github.com/nerdywhiskers/bookkeeping-skills.git`
- **No skill system** — paste a `SKILL.md` in as a system prompt and keep the folder alongside
  it; the reference files are readable on demand

Cross-references between skills use skill names (`bookkeeping-filing`) and relative paths within
a skill (`references/reconciliation.md`), so the set moves as a unit.

## Design

**One config, seven consumers.** `bookkeeping-profile.yml` at the books root holds entity type,
jurisdictions, accounts, tools, policies, and the closed-period marker. Skills read it instead
of re-asking. Schema: `bookkeeping-core/references/profile-schema.md`.

**Safety is structural, not advisory.** Scripts default to dry-run; mutations require an
explicit `--confirm`. `bookkeeping-core/references/safety-rules.md` defines what an agent may do
unattended, what needs per-action approval, and what it must never do — file returns, move
money, delete source documents, edit closed periods.

**Uncertainty routes to the accountant.** Where tax treatment is genuinely unclear, the skills
flag it into `open_questions.accountant` rather than guessing. Deadlines and dollar amounts are
never stated from memory.

**No dependencies.** All three scripts are Python 3.9+ standard library. `pyyaml` is optional
(the scaffolder falls back to a regex reader). Node is needed only for the Actual Budget API.


## Scripts

| Script | Purpose |
|---|---|
| `bookkeeping-setup/scripts/scaffold_books.py` | Creates the folder tree. Additive only — never deletes or overwrites. `--dry-run`, `--minimal`, `--profile`. |
| `bookkeeping-wave-api/scripts/wave.py` | Wave GraphQL client. Reads are open; mutations need `--confirm`. Includes schema introspection. |
| `bookkeeping-email/scripts/send_email.py` | SMTP send. Draft-by-default, scans bodies for credentials and account numbers before allowing a send. |

## Adapting

The content is US-leaning where it names specific forms (W-9, 1099-NEC, Schedule C) and always
says so. To localize: replace those form names, set
`policies.contractor_reporting_threshold`, and rebuild `compliance_calendar` from the local
authority's published deadlines.

The structural logic — separation of funds, reconciliation, the transfer/draw/expense
distinctions, source-of-truth ordering — is jurisdiction-independent.
