#!/usr/bin/env python3
"""Create a small-business bookkeeping folder tree.

Additive only: creates missing folders, never deletes, moves, or overwrites.
Standard library only. Works on Windows, macOS, and Linux.

    python scaffold_books.py --root "F:/Business Admin" --year 2026 --dry-run
    python scaffold_books.py --profile "F:/Business Admin/bookkeeping-profile.yml"
    python scaffold_books.py --root ~/books --year 2027 --minimal
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

MONTHS = [
    "01 - January", "02 - February", "03 - March", "04 - April",
    "05 - May", "06 - June", "07 - July", "08 - August",
    "09 - September", "10 - October", "11 - November", "12 - December",
]


def full_tree(year: str, account_slugs: list[str]) -> list[str]:
    """Standard structure for an LLC / corporation with documents to keep."""
    t = [
        "00 - Entity & Compliance/Formation Documents",
        "00 - Entity & Compliance/Tax ID",
        "00 - Entity & Compliance/Operating Agreement",
        "00 - Entity & Compliance/Annual Reports",
        "00 - Entity & Compliance/Licenses & Registrations",
        "00 - Entity & Compliance/Registered Agent",
        "00 - Entity & Compliance/Insurance",
        f"02 - Bookkeeping/Ledger Exports/{year}/Monthly",
        f"02 - Bookkeeping/Ledger Exports/{year}/Year-End",
        f"02 - Bookkeeping/Reconciliation Notes/{year}",
        "02 - Bookkeeping/Chart of Accounts",
        f"02 - Bookkeeping/Budget Exports/{year}",
        "04 - Clients",
        "05 - Contractors & Vendors",
        f"06 - Taxes/{year}/Accountant Handoff",
        f"06 - Taxes/{year}/Estimated Payments",
        f"06 - Taxes/{year}/Federal",
        f"06 - Taxes/{year}/State",
        f"06 - Taxes/{year}/Local",
        f"06 - Taxes/{year}/Information Returns Sent",
        f"06 - Taxes/{year}/Tax Forms Received",
        f"07 - Reports/{year}/Monthly Reviews",
        f"07 - Reports/{year}/Quarterly Reviews",
        f"07 - Reports/{year}/Annual Review",
        "08 - Templates",
    ]
    for slug in account_slugs:
        for m in MONTHS:
            t.append(f"01 - Banking/{slug}/{year}/{m}")
    for m in MONTHS:
        t.append(f"03 - Receipts/{year}/{m}")
    return t


def minimal_tree(year: str, account_slugs: list[str]) -> list[str]:
    """Flat structure for a sole proprietor with low document volume."""
    t = [
        f"Bookkeeping/{year}",
        f"Reports/{year}",
        f"Taxes/{year}",
        "Clients",
        "Templates",
    ]
    for slug in account_slugs:
        t.append(f"Statements/{slug}/{year}")
    for m in MONTHS:
        t.append(f"Receipts/{year}/{m}")
    return t


CLIENT_TEMPLATE = [
    "00 - Intake Notes",
    "01 - Proposal",
    "02 - Contract & SOW",
    "03 - Invoices",
    "04 - Payments",
    "05 - Deliverables",
    "06 - Change Requests",
    "07 - Closeout",
]

VENDOR_TEMPLATE = ["Tax ID Form", "Contracts", "Invoices", "Payments"]


def read_profile(path: Path) -> dict:
    """Pull root, year, and account slugs from a profile.

    Uses pyyaml when available; falls back to a narrow regex scan so the script
    stays dependency-free. The fallback reads only the few keys it needs.
    """
    text = path.read_text(encoding="utf-8")
    try:
        import yaml  # type: ignore

        data = yaml.safe_load(text) or {}
        books = data.get("books") or {}
        accounts = data.get("accounts") or []
        return {
            "root": books.get("root"),
            "year": str(books.get("first_book_year") or ""),
            "accounts": [a.get("id") for a in accounts if isinstance(a, dict) and a.get("id")],
        }
    except ImportError:
        root = re.search(r"^\s{2}root:\s*(.+)$", text, re.M)
        year = re.search(r"^\s{2}first_book_year:\s*(\d{4})", text, re.M)
        ids = re.findall(r"^\s*-\s*id:\s*(\S+)", text, re.M)
        return {
            "root": root.group(1).strip().strip("\"'") if root else None,
            "year": year.group(1) if year else "",
            "accounts": ids,
        }


def safe_slug(name: str) -> str:
    """Filesystem-safe folder name."""
    cleaned = re.sub(r'[<>:"/\\|?*]', "-", name).strip().rstrip(".")
    return cleaned or "unnamed"


def create(paths: list[Path], dry_run: bool) -> tuple[int, int]:
    made = existed = 0
    for p in paths:
        if p.exists():
            existed += 1
            continue
        made += 1
        print(f"  + {p}")
        if not dry_run:
            p.mkdir(parents=True, exist_ok=True)
    return made, existed


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", help="books root folder")
    ap.add_argument("--profile", help="bookkeeping-profile.yml to read root/year/accounts from")
    ap.add_argument("--year", action="append", help="fiscal year (repeatable)")
    ap.add_argument("--account", action="append", help="account slug for statement folders (repeatable)")
    ap.add_argument("--minimal", action="store_true", help="flat structure for low document volume")
    ap.add_argument("--client", action="append", help="also scaffold a client project folder: 'Client/Project'")
    ap.add_argument("--vendor", action="append", help="also scaffold a vendor folder")
    ap.add_argument("--dry-run", action="store_true", help="print without creating")
    args = ap.parse_args()

    root_str, years, accounts = args.root, args.year or [], args.account or []

    if args.profile:
        prof = read_profile(Path(args.profile).expanduser())
        root_str = root_str or prof["root"]
        if not years and prof["year"]:
            years = [prof["year"]]
        accounts = accounts or prof["accounts"]

    if not root_str:
        ap.error("need --root or --profile with books.root set")
    if not years:
        ap.error("need --year (or first_book_year in the profile)")
    if not accounts:
        accounts = ["Checking", "Credit Card"]

    root = Path(root_str).expanduser()
    accounts = [safe_slug(a) for a in accounts]

    print(f"{'DRY RUN - nothing will be created' if args.dry_run else 'Creating'}")
    print(f"Root:     {root}")
    print(f"Years:    {', '.join(years)}")
    print(f"Accounts: {', '.join(accounts)}")
    print(f"Layout:   {'minimal' if args.minimal else 'full'}\n")

    build = minimal_tree if args.minimal else full_tree
    paths: list[Path] = [root]
    for y in years:
        paths += [root / rel for rel in build(str(y), accounts)]

    for spec in args.client or []:
        client, _, project = spec.partition("/")
        base = root / ("Clients" if args.minimal else "04 - Clients") / safe_slug(client)
        base = base / safe_slug(project) if project else base
        paths += [base / sub for sub in CLIENT_TEMPLATE]

    for vendor in args.vendor or []:
        base = root / ("Vendors" if args.minimal else "05 - Contractors & Vendors") / safe_slug(vendor)
        paths += [base / sub for sub in VENDOR_TEMPLATE]

    # Deduplicate while keeping parents ahead of children.
    seen, ordered = set(), []
    for p in paths:
        if p not in seen:
            seen.add(p)
            ordered.append(p)

    made, existed = create(ordered, args.dry_run)

    print(f"\n{made} folder(s) {'would be created' if args.dry_run else 'created'}, {existed} already existed.")
    if args.dry_run:
        print("Re-run without --dry-run to apply.")
    else:
        print("Next: copy the templates from the skill's assets/ into the Templates folder.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
