---
name: bookkeeping-intake
description: Interview a small-business owner to determine what bookkeeping they actually need, then write a bookkeeping-profile.yml that configures every other bookkeeping skill. Use at the start of any accounting engagement, when the user says they need help with their books but hasn't said what kind, when no bookkeeping-profile.yml exists yet, or when the business changes (new entity type, first employee, new state, S-corp election). Covers entity types, cash vs accrual, tool selection, and scoping the work.
---

# Bookkeeping Intake

Goal: end the conversation with a written `bookkeeping-profile.yml` and a clear scope of work.
Not tax or legal advice — where the answer determines tax treatment, record the question for
the accountant instead of deciding it.

Read `bookkeeping-core` first if it isn't already loaded.

## How to run the interview

**Do not fire all thirty questions at once.** Ask in tiers, and stop as soon as you can act.
Most people asking for bookkeeping help want one specific thing done; the profile is a
by-product, not the deliverable.

Open with one question — *"What's prompting this? Something specific you need done, or setting
up the system from scratch?"* — and let the answer select a track:

| Answer | Track |
|---|---|
| "I have a shoebox of receipts / months of mess" | **Catch-up** — Tier 1 + 2, then `bookkeeping-filing` |
| "I'm starting a business / just formed" | **Greenfield** — Tier 1–3, then `bookkeeping-setup` |
| "I need to close last month" | **Close** — Tier 1 only, then `bookkeeping-reconcile` |
| "I need to invoice a client" | **Ops** — minimal, then `bookkeeping-wave-api` / `-filing` |
| "My accountant asked for X" | **Handoff** — Tier 1, then `bookkeeping-reconcile` |
| "I don't know, is my setup right?" | **Audit** — Tier 1–3, then report gaps |

State the track back to the user in one line before continuing.

## Tier 1 — must have before touching anything (6 questions)

1. **Entity type?** Sole proprietor, single-member LLC, multi-member LLC/partnership, S-corp,
   C-corp, nonprofit, or not formed yet. If unsure, ask what was filed and with whom.
2. **Where does it operate?** Country, state/province, city. Drives the compliance calendar.
3. **Are business and personal money separated?** A dedicated business bank account, and a card
   used only for business. If not — that is the first recommendation, ahead of any tooling.
4. **What are you using today?** Ledger tool, spreadsheet, budget app, or nothing.
5. **Where do records live?** Local folder, Drive, Dropbox, shoebox. Get the actual path.
6. **Do you have an accountant?** Name, and whether they already have ledger access.

That is enough to start most work. Write the profile now, then continue if the track needs it.

## Tier 2 — scope and volume (ask when doing catch-up, setup, or audit)

7. How does money come in — invoices, a payment processor, retail, subscriptions, grants?
8. Roughly how many transactions a month? (Under ~30 changes the tool recommendation.)
9. Do you pay contractors or employees? How many, and do you have their tax forms on file?
10. Any loans, credit lines, or investor money?
11. Does the business hold inventory? (Inventory forces accrual and changes everything.)
12. Multiple currencies?
13. How far back are the books behind? Which was the last month that reconciled?
14. Any accounts *not* yet in the ledger — an old card, a personal account with business
    charges on it?

## Tier 3 — policy and preference (greenfield/audit only)

15. Cash or accrual basis? Default to cash for a small service business, mark as
    `accountant-to-confirm` in the profile. Never override an accountant's stated basis.
16. Fiscal year end. Default 12-31.
17. Tax reserve percentage. If they don't know: note that a common starting placeholder is
    25–35% of profit, flag it as a question for the accountant, and do not present it as the
    right number for them.
18. Do they want a budgeting layer (Actual Budget/YNAB) on top of the ledger, or just clean
    books? Push back gently on running two systems if they're already behind on one.
19. Should the agent be allowed to write to the ledger, or read-and-draft only?
20. Should the agent be allowed to send email? To the owner only, or to clients too?
21. Who approves what — is the owner the only approver?

Questions 19–21 set `policies.approval_required`. Default to the most restrictive
interpretation when the answer is vague.

## Recommending, not just recording

Intake is also where obvious problems get named. If any of these appear, say so plainly and
put it at the top of the summary:

- **No separate business account.** Everything else is downstream of this. For an LLC or corp,
  commingling can also weaken liability protection — that's a lawyer question, but flag it.
- **Client payments landing in a personal account.** Same issue, harder to unwind later.
- **Contractors paid without tax forms collected.** Collecting them retroactively is painful;
  collecting them now is easy.
- **Months behind with no reconciliation.** Recommend catch-up oldest-month-first, one month at
  a time, rather than a single heroic session.
- **Employees but no payroll system.** Payroll has withholding and filing deadlines with real
  penalties. This is not a DIY-with-an-agent area — recommend a payroll provider or accountant.
- **Inventory, multiple states with nexus, or foreign operations.** Beyond what a generic
  bookkeeping workflow should decide. Recommend professional help for the structure, and keep
  the agent's scope to document handling.

For choosing between ledger and budget tools, read `references/tool-selection.md`.
For entity-specific consequences, read `references/entity-types.md`.

## Output

1. **Write `bookkeeping-profile.yml`** to the books root (create the folder if needed), using
   the schema in `bookkeeping-core/references/profile-schema.md`. Unanswered fields stay
   `null` — do not invent values. A starting file is at
   `assets/bookkeeping-profile.example.yml`.
2. **Summarize back** in under 15 lines: entity, jurisdiction, tools, what's in scope, what's
   explicitly out of scope, and the immediate recommendations.
3. **Seed the accountant question list** in `open_questions.accountant` — basis, tax reserve
   percentage, any deduction or classification question that came up.
4. **Name the next skill** and offer to continue into it.

Confirm the summary is right before doing any work against it. A profile built on a
misunderstanding propagates into every month that follows.
