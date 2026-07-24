# Dependencies

What the bookkeeping skills need, what each is for, and how to install it. **Always ask before
installing**, show the exact command, and prefer the least invasive option.

## Check first

```bash
python --version          # or python3 --version
python -c "import yaml; print('pyyaml', yaml.__version__)"
node --version
git --version
```

Report as a table — installed version or "missing" — and only recommend what the profile's
configuration actually requires.

## Required

**Python 3.9+** — runs the scripts in these skills (`scaffold_books.py`, `wave.py`,
`send_email.py`). All are standard-library only apart from the optional yaml read.

| Platform | Install |
|---|---|
| Windows | `winget install Python.Python.3.12` |
| macOS | `brew install python@3.12` |
| Debian/Ubuntu | `sudo apt install python3 python3-pip python3-venv` |
| Fedora | `sudo dnf install python3 python3-pip` |

**pyyaml** — parsing `bookkeeping-profile.yml`. The scaffolder falls back to a regex reader
without it, but every other skill wants real YAML parsing.

```bash
python -m pip install --user pyyaml
```

Prefer a virtual environment if the user has one convention already:

```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate     macOS/Linux:  source .venv/bin/activate
pip install pyyaml
```

## Optional, by feature

**Node.js 18+** — only for the Actual Budget API (`@actual-app/api` is Node-only). Skip
entirely if the budget layer isn't in use or if reading Actual's exported CSV is enough.

| Platform | Install |
|---|---|
| Windows | `winget install OpenJS.NodeJS.LTS` |
| macOS | `brew install node` |
| Debian/Ubuntu | `curl -fsSL https://deb.nodesource.com/setup_lts.x \| sudo -E bash - && sudo apt install -y nodejs` |

```bash
mkdir actual-scripts && cd actual-scripts && npm init -y && npm install @actual-app/api
```

**Git** — version control for the books folder. Genuinely valuable for plain-text ledgers
(beancount/hledger), largely pointless for a folder of PDFs. If used, write `.gitignore`
**before** the first commit:

```gitignore
.env
*.env
secrets/
.venv/
node_modules/
actual-data/
```

**A password manager** — required before any API setup. Tokens must not live in a plain file
inside a synced folder.

**PDF text extraction** (`pdfplumber`, `pypdf`) — only if the workflow includes reading
statement PDFs programmatically. Manual review is usually faster and more reliable for a
handful of monthly statements. Don't install speculatively.

**OCR** (`tesseract`) — only for bulk photo-receipt processing. Heavy install, mediocre
accuracy on crumpled receipts. Almost never worth it under a few hundred receipts a month.

## Credentials

Secrets go in the OS credential store or a `.env` outside the synced books folder, referenced
from the profile by variable **name** only.

```bash
# .env  — never committed, never synced
WAVE_ACCESS_TOKEN=...
WAVE_BUSINESS_ID=...
SMTP_PASSWORD=...
```

Load into the session:

```bash
# PowerShell
Get-Content .env | ForEach-Object { if ($_ -match '^(\w+)=(.*)$') { [Environment]::SetEnvironmentVariable($Matches[1], $Matches[2]) } }

# bash/zsh
set -a; source .env; set +a
```

Verify a credential is present without printing it:

```bash
python -c "import os;t=os.environ.get('WAVE_ACCESS_TOKEN');print(f'{t[:4]}...{t[-4:]}' if t else 'MISSING')"
```

## What not to install

- Anything paid, or any trial that requires the user's payment details — that's their decision
  to make, on their account.
- A second ledger tool alongside an existing one.
- Bank-scraping libraries that require storing bank login credentials. Use the ledger's own
  bank feed, or import statement exports (CSV/OFX/QFX) manually.
