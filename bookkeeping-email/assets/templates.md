# Email Templates

Fill placeholders from the ledger and the profile — never from memory. Every amount, invoice
number, and date must be verified against the books before drafting.

Keep them short. A three-line reminder gets paid faster than a paragraph of apology.

---

## Invoice delivery

> **Subject:** Invoice {{number}} — {{business_name}}
>
> Hi {{contact_first_name}},
>
> Attached is invoice {{number}} for {{description}}, {{amount}}, due {{due_date}}.
>
> {{payment_instructions}}
>
> Happy to answer any questions.
>
> {{sender_name}}
> {{business_name}}

---

## Reminder — due date +1

> **Subject:** Invoice {{number}} — due {{due_date}}
>
> Hi {{contact_first_name}},
>
> Quick note that invoice {{number}} for {{amount}} was due {{due_date}}. Copy attached in case
> it's useful.
>
> If it's already on its way, please ignore this.
>
> {{sender_name}}

---

## Reminder — +7 days

> **Subject:** Invoice {{number}} — {{amount}} outstanding
>
> Hi {{contact_first_name}},
>
> Following up on invoice {{number}} for {{amount}}, due {{due_date}} and now {{days}} days
> outstanding.
>
> Could you let me know when it's scheduled for payment, or who I should contact in accounts
> payable?
>
> {{sender_name}}

---

## Reminder — +14 days

> **Subject:** Overdue: invoice {{number}} — {{amount}}
>
> Hi {{contact_first_name}},
>
> Invoice {{number}} for {{amount}} is now {{days}} days past its {{due_date}} due date, and I
> haven't been able to confirm a payment date.
>
> Could you confirm status this week? {{optional: per our agreement, new work is paused until
> the balance is cleared.}}
>
> {{sender_name}}

Anything beyond this point — final notices, late fees, collections — is the owner's decision,
not the agent's. Escalate to them.

---

## Payment received

> **Subject:** Payment received — invoice {{number}}
>
> Hi {{contact_first_name}},
>
> Received {{amount}} on {{date}} for invoice {{number}}. {{"Paid in full, thank you." | "This
> leaves a balance of {{balance}}, due {{balance_due_date}}."}}
>
> {{sender_name}}

---

## Contractor tax form request

Send on the **first** payment, not in January.

> **Subject:** Tax form needed before payment — {{business_name}}
>
> Hi {{contractor_name}},
>
> Before I process your invoice, I need a completed {{tax_form}} on file. It's what lets me
> report payments correctly at year end.
>
> {{secure_upload_instructions}}
>
> Send it back and I'll get the payment out.
>
> {{sender_name}}

Never ask for a tax ID number in plain email body text. Request the completed form through a
secure upload or an encrypted attachment.

---

## Monthly summary to the owner

> **Subject:** {{month}} bookkeeping — {{status}}
>
> {{month}} is {{closed | closed except <account> | not closed}}.
>
> **Numbers ({{basis}} basis)**
> - Income: {{income}} ({{delta}} vs {{prior_month}})
> - Expenses: {{expenses}}
> - Net: {{net}}
> - Cash: {{cash}} · Tax reserve: {{reserve}}
>
> **Needs your attention**
> - {{items}}
>
> **Questions for {{accountant_name}}**
> - {{questions}}
>
> Full review: {{path_to_review_note}}

---

## Accountant handoff

> **Subject:** {{year}} books — handoff package
>
> Hi {{accountant_name}},
>
> {{year}} is closed and reconciled through {{closed_through}}. The package is at
> {{location_or_attached}}:
>
> - P&L and balance sheet for {{year}}
> - General ledger
> - Bank, card, and processor statements (all periods)
> - Owner contributions and draws summary
> - Contractor totals and tax forms
> - Estimated payments made
>
> Open questions are in the attached list — {{count}} items, the significant one being
> {{summary}}.
>
> {{"You have direct ledger access." | "Let me know if you'd rather have direct access than
> exports."}}
>
> {{sender_name}}

---

## Document request to the owner

> **Subject:** Missing for {{month}} close — {{count}} items
>
> To finish {{month}} I need:
>
> - {{item}} — {{why}}
>
> {{"Everything else is done and reconciled; this is the last gap."}}
