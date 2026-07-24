# Email Provider Setup

Goal: a working SMTP send with an **app-specific password**, never the account password.

The user does these steps in a browser. Walk them through it and wait; an agent cannot and
should not do it for them.

## Prefer the ledger's own sending

Before setting up SMTP at all: if the task is sending an **invoice**, the accounting tool
almost certainly does it better. Wave, QuickBooks, and Xero send invoices with a payment link,
track sent/viewed/paid status, and record the send against the invoice. SMTP gives you a PDF in
an inbox and no tracking.

Use SMTP for summaries, reminders, and document requests. Use the ledger for invoices.

## Gmail / Google Workspace

App passwords require 2-Step Verification first.

1. [myaccount.google.com/security](https://myaccount.google.com/security) → turn on **2-Step
   Verification** if it isn't already.
2. Same page → **App passwords** (search for it if it isn't visible; it only appears once 2SV
   is on).
3. Create one named `Bookkeeping Agent`.
4. Copy the 16-character password. It's shown once.

```
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=you@yourdomain.com
SMTP_PASSWORD=<16-char app password>
```

The username is the full address. Strip the spaces Google displays in the password.

Workspace accounts: an admin can disable app passwords or SMTP entirely. If auth fails with
correct credentials, that's the likely reason — check with the admin rather than retrying.

## Outlook / Microsoft 365

Microsoft has been restricting basic SMTP auth. Personal accounts may still allow an app
password; many business tenants have it disabled in favor of OAuth.

1. [account.microsoft.com/security](https://account.microsoft.com/security) → enable two-step
   verification.
2. **Advanced security options** → **App passwords** → create one.

```
SMTP_HOST=smtp.office365.com
SMTP_PORT=587
```

If authentication fails despite correct credentials, the tenant has disabled SMTP auth.
Don't work around it — use the ledger's sending, or draft-only mode.

## Transactional providers (SendGrid, Postmark, Mailgun, SES)

Better deliverability than consumer SMTP, and a free tier is usually enough for bookkeeping
volume. Worth it if reminders are landing in spam.

Requires verifying the sending domain (SPF/DKIM DNS records). One-time setup, meaningful
improvement in whether invoices get seen.

```
SMTP_HOST=smtp.sendgrid.net     # or smtp.postmarkapp.com, etc.
SMTP_PORT=587
SMTP_USERNAME=apikey            # provider-specific; check their docs
SMTP_PASSWORD=<api key>
```

## Any other provider

Find "SMTP settings" in their help docs. You need host, port, and whether it uses STARTTLS
(port 587) or implicit TLS (port 465). `send_email.py` handles both — it picks based on the
port.

## Storing the credential

Environment variable or OS credential store. Never in the books folder, never in a file that
syncs, never in version control.

```powershell
[Environment]::SetEnvironmentVariable('SMTP_PASSWORD', 'app-password', 'User')
```

```bash
export SMTP_PASSWORD='app-password'
```

Or a gitignored `.env` outside the books folder — see
`bookkeeping-setup/references/dependencies.md`.

Record only the variable names in `bookkeeping-profile.yml`.

## Verify

Send to the owner's own address first, never to a client:

```bash
python scripts/send_email.py --to owner@example.com \
  --subject "Bookkeeping agent test" --body "Test message." --confirm
```

Check it arrived, that the From address is right, and that it didn't land in spam. A test
that lands in spam means clients won't see reminders either — fix deliverability before relying
on it.

## Deliverability

If mail lands in spam:

- Send from a domain address, not a free consumer one.
- Set up SPF and DKIM for the domain (the provider's docs walk through the DNS records).
- Avoid all-caps subjects, excessive punctuation, and "URGENT."
- Keep the first client email plain — heavy HTML and multiple links from an unknown sender
  score badly.

## Troubleshooting

| Symptom | Cause |
|---|---|
| `SMTPAuthenticationError` | Account password used instead of an app password; or 2FA not enabled; or the app password was revoked |
| Auth fails with a correct app password | Provider or tenant has SMTP auth disabled |
| Connection times out | Wrong port, or a firewall blocking 587/465 |
| `SSLError` | Port/TLS mismatch — 587 uses STARTTLS, 465 uses implicit TLS |
| Sends but never arrives | Deliverability. Check spam, then SPF/DKIM |
| From address differs from what was set | Provider rewrote it — the address must be verified with them first |
