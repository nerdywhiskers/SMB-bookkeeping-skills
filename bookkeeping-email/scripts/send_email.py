#!/usr/bin/env python3
"""Send bookkeeping email over SMTP. Standard library only.

Draft by default: without --confirm it renders the message and exits without sending.

    SMTP_USERNAME=books@example.com
    SMTP_PASSWORD=<app-specific password, never the account password>

    python send_email.py --to ap@acme.com --subject "Invoice 0003" --body-file draft.md
    python send_email.py --to ap@acme.com --subject "Invoice 0003" \
        --body-file draft.md --attach invoice.pdf --confirm

--confirm is the human approval gate. Do not pass it in the same step that produced the
draft; show the rendered message to the owner and get a yes for that specific message first.
"""

from __future__ import annotations

import argparse
import mimetypes
import os
import re
import smtplib
import ssl
import sys
from email.message import EmailMessage
from pathlib import Path

ADDR = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

# Patterns that should never leave in an outbound body. Not exhaustive - a backstop
# for the obvious cases, not a substitute for reading the draft.
RISKY = [
    (re.compile(r"\b\d{3}-\d{2}-\d{4}\b"), "possible SSN"),
    (re.compile(r"\b\d{2}-\d{7}\b"), "possible EIN"),
    (re.compile(r"\b(?:\d[ -]?){13,16}\b"), "possible card number"),
    (re.compile(r"(?i)\b(password|api[_ -]?key|access[_ -]?token|secret)\b\s*[:=]"), "credential"),
    (re.compile(r"(?i)\brouting\s*(number|#)\b"), "bank routing number"),
]


class MailError(RuntimeError):
    pass


def env(name: str, what: str) -> str:
    v = os.environ.get(name)
    if not v:
        raise MailError(
            f"{name} is not set in this shell ({what}).\n"
            "  PowerShell: $env:%s = '...'\n"
            "  bash:       export %s=..." % (name, name)
        )
    return v


def check_addresses(addrs: list[str]) -> None:
    bad = [a for a in addrs if not ADDR.match(a)]
    if bad:
        raise MailError("malformed address(es): " + ", ".join(bad))


def scan_body(text: str) -> list[str]:
    return [why for pat, why in RISKY if pat.search(text)]


def build(args, body: str) -> EmailMessage:
    msg = EmailMessage()
    msg["From"] = args.sender or env("SMTP_USERNAME", "the sending address")
    msg["To"] = ", ".join(args.to)
    if args.cc:
        msg["Cc"] = ", ".join(args.cc)
    if args.reply_to:
        msg["Reply-To"] = args.reply_to
    msg["Subject"] = args.subject
    msg.set_content(body)

    for spec in args.attach or []:
        p = Path(spec).expanduser()
        if not p.is_file():
            raise MailError(f"attachment not found: {p}")
        ctype, _ = mimetypes.guess_type(p.name)
        maintype, _, subtype = (ctype or "application/octet-stream").partition("/")
        msg.add_attachment(p.read_bytes(), maintype=maintype, subtype=subtype, filename=p.name)
    return msg


def preview(msg: EmailMessage, body: str, attachments: list[str]) -> None:
    bar = "=" * 72
    print(bar)
    print(f"From:    {msg['From']}")
    print(f"To:      {msg['To']}")
    if msg["Cc"]:
        print(f"Cc:      {msg['Cc']}")
    if msg["Reply-To"]:
        print(f"Reply-To:{msg['Reply-To']}")
    print(f"Subject: {msg['Subject']}")
    if attachments:
        for a in attachments:
            p = Path(a).expanduser()
            size = f"{p.stat().st_size / 1024:.0f} KB" if p.is_file() else "MISSING"
            print(f"Attach:  {p.name}  ({size})")
    print(bar)
    print(body)
    print(bar)


def send(msg: EmailMessage, host: str, port: int, user: str, password: str) -> None:
    ctx = ssl.create_default_context()
    try:
        if port == 465:
            with smtplib.SMTP_SSL(host, port, context=ctx, timeout=30) as s:
                s.login(user, password)
                s.send_message(msg)
        else:
            with smtplib.SMTP(host, port, timeout=30) as s:
                s.ehlo()
                s.starttls(context=ctx)
                s.ehlo()
                s.login(user, password)
                s.send_message(msg)
    except smtplib.SMTPAuthenticationError as e:
        raise MailError(
            "SMTP authentication failed. Most likely causes:\n"
            "  - using the account password instead of an app-specific password\n"
            "  - two-factor auth not enabled (required before app passwords can be created)\n"
            "  - the app password was revoked\n"
            f"Server said: {e.smtp_error.decode('utf-8', 'replace') if e.smtp_error else e}"
        ) from e
    except smtplib.SMTPException as e:
        raise MailError(f"SMTP error: {e}") from e
    except OSError as e:
        raise MailError(f"could not reach {host}:{port} - {e}") from e


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--to", action="append", required=True, help="recipient (repeatable)")
    p.add_argument("--cc", action="append")
    p.add_argument("--subject", required=True)
    p.add_argument("--body-file", help="path to the message body (plain text or markdown)")
    p.add_argument("--body", help="inline body text")
    p.add_argument("--attach", action="append", help="file to attach (repeatable)")
    p.add_argument("--sender", help="From address; defaults to SMTP_USERNAME")
    p.add_argument("--reply-to")
    p.add_argument("--smtp-host", default=os.environ.get("SMTP_HOST", "smtp.gmail.com"))
    p.add_argument("--smtp-port", type=int, default=int(os.environ.get("SMTP_PORT", "587")))
    p.add_argument("--confirm", action="store_true",
                   help="actually send; requires per-message owner approval")
    p.add_argument("--allow-risky", action="store_true",
                   help="send despite a sensitive-content warning (say why in the session note)")
    args = p.parse_args()

    try:
        if not (args.body or args.body_file):
            raise MailError("provide --body or --body-file")
        body = Path(args.body_file).expanduser().read_text(encoding="utf-8") if args.body_file else args.body

        recipients = list(args.to) + list(args.cc or [])
        check_addresses(recipients)

        msg = build(args, body)
        preview(msg, body, args.attach or [])

        warnings = scan_body(body)
        if warnings:
            print("\nWARNING - the body may contain sensitive data:")
            for w in warnings:
                print(f"  - {w}")
            print("Remove it, or pass --allow-risky if it is a false positive.")
            if not args.allow_risky:
                return 2

        if not args.confirm:
            print("\nDRAFT - nothing was sent.")
            print("Show this to the owner. If they approve THIS message, re-run with --confirm.")
            return 0

        user = env("SMTP_USERNAME", "the SMTP login")
        password = env("SMTP_PASSWORD", "the app-specific password")
        send(msg, args.smtp_host, args.smtp_port, user, password)
        print(f"\nSent to {', '.join(recipients)}.")
        print("File a copy in the client folder and note it in the session log.")
        return 0

    except MailError as e:
        print(f"\nError: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
