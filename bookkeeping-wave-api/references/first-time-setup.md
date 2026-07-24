# Wave API — First-Time Setup

Roughly 15 minutes. Steps 1–2 happen in the browser and cannot be done by an agent — walk the
user through them and wait.

## Step 1 — Create an application

1. Sign in at [my.waveapps.com](https://my.waveapps.com).
2. Profile menu (bottom-left) → **Manage Applications**.
3. **+ Create New Application**.
4. Fill in:
   - **Application Name** — e.g. `Bookkeeping Agent`
   - **Description** — e.g. `Personal agent for LLC bookkeeping`
   - **Website URL** — `https://localhost`
   - **Redirect URI** — `https://localhost/callback`
5. **Save**.

The URLs are placeholders. They matter for the OAuth authorization-code flow, which a personal
agent using a full-access token does not use. If the user is building something multi-user or
distributing it, they need real OAuth and real URLs — different situation, out of scope here.

A **Client ID** and **Client Secret** appear. Save them in a password manager. They aren't
needed for the token flow below, but reissuing them later is a nuisance.

## Step 2 — Create an access token

1. On Manage Applications, click the application's name.
2. Click **Create token**.
3. **Copy it immediately** — it is shown once and cannot be retrieved later.
4. Store it in a password manager.

This is a full-access token. Anyone holding it can read and modify the Wave account. Treat it
like the account password:

- Never paste it into a chat, a note, a commit, or a plain file inside a synced folder.
- Never let an agent echo it back. Confirming it works means showing `abcd…wxyz`, not the token.
- If it's ever exposed: Manage Applications → the app → **Revoke**, then create a new one.
  Immediately. Revocation is instant and free; a leaked token isn't.

## Step 3 — Put it in the environment

```powershell
# PowerShell, current session
$env:WAVE_ACCESS_TOKEN = 'paste-here'

# PowerShell, persistent for this user
[Environment]::SetEnvironmentVariable('WAVE_ACCESS_TOKEN', 'paste-here', 'User')
```

```bash
# bash / zsh, current session
export WAVE_ACCESS_TOKEN='paste-here'
```

Or a `.env` file kept **outside** the books folder and gitignored — see
`bookkeeping-setup/references/dependencies.md` for loading it.

Verify without printing it:

```bash
python scripts/wave.py whoami
```

Expected: the account holder's name and email. A 401 means the variable isn't set in *this*
shell (the most common cause by far), or the token was revoked.

## Step 4 — Find the business ID

```bash
python scripts/wave.py businesses
```

Wave supports multiple businesses per account, and every query needs to know which one. The
command prints each business with its ID.

The ID is an opaque string. Copy it verbatim — never reconstruct, decode, or edit one.

```powershell
$env:WAVE_BUSINESS_ID = 'paste-here'
```

If the list is empty, the token belongs to a different Wave account than expected, or the
business is archived.

## Step 5 — Record it in the profile

Variable **names** only, never values:

```yaml
systems:
  ledger:
    tool: wave
    role: source-of-truth
    api:
      enabled: true
      token_env: WAVE_ACCESS_TOKEN
      business_id_env: WAVE_BUSINESS_ID
```

## Step 6 — Verify

```bash
python scripts/wave.py whoami        # auth works
python scripts/wave.py accounts      # chart of accounts comes back
python scripts/wave.py customers     # customer list comes back
python scripts/wave.py invoices      # invoices come back
```

All four should return data from the expected business. If `accounts` returns something that
looks like a different business, the wrong business ID is set.

## Before the first write

Wave has **no sandbox**. Every mutation hits real books.

Create a second business in the Wave account (Manage Businesses → Add a business), point
`WAVE_BUSINESS_ID` at it, and practice there. Then switch back — and double-check which ID is
set before the first real mutation. Reading is always safe; writing to the wrong business
creates records someone has to find and remove.

## Connectors as an alternative

Third-party MCP connectors and integration services wrap the Wave API behind ready-made tools.
They can be quicker to set up than a script.

The trade-off is real and worth stating to the user: a connector means handing a full-access
Wave token to a third party, and most are trials or subscriptions. The direct-API path here
costs nothing, keeps the token local, and has no ongoing dependency. If the user prefers a
connector, that's a legitimate choice — make sure they understand the token custody question
before they paste it in.

## Troubleshooting

| Symptom | Cause and fix |
|---|---|
| `401 unauthenticated` | Env var not set in this shell (check with the fingerprint command), or token revoked. Restart the terminal after setting a persistent variable. |
| `businesses` returns empty | Token belongs to another account, or the business is archived. |
| `Cannot query field X on type Y` | Not in the public schema. Run `introspect --type Y` and rebuild the query — don't guess variants. |
| A report exists in the UI but not the API | Wave's public API is narrower than the web app. Export from the UI. |
| `HTTP 429` | Rate limited. The client retries with backoff; reduce page size or cache reads locally. |
| Mutation returns `didSucceed: false` | Read `inputErrors` — it names the field and the problem. |
| IDs look like garbage | Wave IDs are opaque encoded strings. Correct. Use verbatim. |

## Limits

Wave publishes per-minute and per-day request limits. Ordinary bookkeeping uses a handful of
requests per session, well inside them; a naive full-history pull can hit them. If limits
become relevant, cache reads to a local JSON file rather than re-querying, and raise
`--max-pages` deliberately rather than by default.

Check the [Wave Developer Portal](https://developer.waveapps.com/) for current limits and
schema — treat this file's specifics as a starting point, and the live schema as authoritative.
