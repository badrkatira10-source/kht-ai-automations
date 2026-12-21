#!/usr/bin/env python3
"""
lead_processor.py - Clean, de-duplicate and score leads from website forms.

Typical problem: your contact form exports a messy CSV (typos in emails,
phones in many formats, duplicate submissions, spam). This script turns it
into a clean, prioritised list you can import into a CRM or follow up on.

What it does
------------
1. Normalises names, emails and phone numbers.
2. Validates emails (format + disposable-domain list) and flags invalid rows.
3. Removes duplicates (same email, or same phone when there is no email).
4. Scores each lead 0-100 with transparent, editable rules and labels it
   HOT / WARM / COLD.
5. Writes ``leads_clean.csv``, ``leads_rejected.csv`` and ``summary.json``.

Input CSV columns (header names are case-insensitive, extra columns are kept):
    name, email, phone, message, source

Usage
-----
    python automations/lead_processor.py leads.csv
    python automations/lead_processor.py leads.csv --default-country-code 34 --output-dir output

Uses only the Python standard library. Privacy note: leads are personal data -
process them according to GDPR/LOPD or the rules of your country, and never
commit real lead files to a public repository (``output/`` is git-ignored).
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

# --------------------------------------------------------------------------- #
# Configuration - tweak these to fit your business
# --------------------------------------------------------------------------- #
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")

# A few well-known throwaway providers. Extend as needed.
DISPOSABLE_DOMAINS = {
    "mailinator.com",
    "10minutemail.com",
    "guerrillamail.com",
    "tempmail.com",
    "yopmail.com",
    "trashmail.com",
}

# Words in the message that suggest buying intent (add your own, any language).
INTENT_KEYWORDS = {
    "quote", "price", "budget", "hire", "buy", "urgent", "appointment", "book", "booking",
    "presupuesto", "precio", "contratar", "comprar", "urgente", "cita", "reservar", "reserva",
}

# Words that suggest spam.
SPAM_KEYWORDS = {"viagra", "casino", "crypto giveaway", "seo services", "click here", "free money"}

# Sources considered high intent.
HIGH_INTENT_SOURCES = {"contact form", "quote form", "phone call", "referral", "formulario"}

HOT_THRESHOLD = 70
WARM_THRESHOLD = 40


# --------------------------------------------------------------------------- #
# Normalisation helpers
# --------------------------------------------------------------------------- #
def normalize_name(raw: str) -> str:
    """Collapse whitespace and apply Title Case (keeps short particles lowercase)."""
    words = " ".join(raw.split()).split(" ")
    particles = {"de", "del", "la", "los", "las", "van", "von", "da", "di"}
    fixed = [w.lower() if w.lower() in particles and i > 0 else w.capitalize() for i, w in enumerate(words)]
    return " ".join(fixed).strip()


def normalize_email(raw: str) -> str:
    """Lowercase and strip spaces / surrounding punctuation."""
    return raw.strip().strip("<>;,").lower().replace(" ", "")


def normalize_phone(raw: str, default_country_code: str = "") -> str:
    """Return the phone in ``+<digits>`` form, or ``""`` if it does not look valid.

    * ``00`` prefix is converted to ``+``.
    * Numbers without a country code get ``default_country_code`` (if given).
    * Valid length: 8-15 digits (E.164 maximum is 15).
    """
    text = raw.strip()
    if not text:
        return ""
    has_plus = text.startswith("+")
    digits = re.sub(r"\D", "", text)
    if digits.startswith("00"):
        digits, has_plus = digits[2:], True
    if not has_plus and default_country_code:
        digits = default_country_code.lstrip("+") + digits.lstrip("0")
    if not 8 <= len(digits) <= 15:
        return ""
    return f"+{digits}"


def is_valid_email(email: str) -> bool:
    if not EMAIL_RE.match(email):
        return False
    return email.rsplit("@", 1)[1] not in DISPOSABLE_DOMAINS


# --------------------------------------------------------------------------- #
# Scoring
# --------------------------------------------------------------------------- #
def score_lead(lead: dict) -> tuple[int, list[str]]:
    """Score a lead from 0 to 100 and return the reasons (for transparency)."""
    score, reasons = 0, []

    if lead["email"]:
        score += 25
        reasons.append("valid email +25")
        local, domain = lead["email"].split("@")
        free = {"gmail.com", "hotmail.com", "outlook.com", "yahoo.com", "icloud.com"}
        if domain not in free:
            score += 10
            reasons.append("business-like email domain +10")
    if lead["phone"]:
        score += 20
        reasons.append("phone provided +20")

    message = lead["message"].lower()
    # Whole-word match so "urgent" and "urgente" do not double count.
    words = set(re.findall(r"\w+", message))
    hits = sorted(INTENT_KEYWORDS & words)
    if hits:
        points = min(30, 10 * len(hits))
        score += points
        reasons.append(f"intent keywords ({', '.join(hits)}) +{points}")
    if len(message) >= 40:
        score += 10
        reasons.append("detailed message +10")
    if lead["source"].lower() in HIGH_INTENT_SOURCES:
        score += 5
        reasons.append("high-intent source +5")

    if any(k in message for k in SPAM_KEYWORDS) or len(re.findall(r"https?://", message)) >= 2:
        score -= 60
        reasons.append("spam signals -60")

    return max(0, min(100, score)), reasons


def label_for(score: int) -> str:
    if score >= HOT_THRESHOLD:
        return "HOT"
    if score >= WARM_THRESHOLD:
        return "WARM"
    return "COLD"


# --------------------------------------------------------------------------- #
# Pipeline
# --------------------------------------------------------------------------- #
def read_leads(path: Path) -> list[dict]:
    """Read the CSV with lower-cased headers; tolerates a UTF-8 BOM."""
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in row.items()} for row in reader]


def process(rows: list[dict], default_country_code: str = "") -> tuple[list[dict], list[dict]]:
    """Return ``(clean_leads, rejected_leads)``."""
    clean: list[dict] = []
    rejected: list[dict] = []
    seen_emails: set[str] = set()
    seen_phones: set[str] = set()

    for row in rows:
        lead = {
            "name": normalize_name(row.get("name", "")),
            "email": normalize_email(row.get("email", "")),
            "phone": normalize_phone(row.get("phone", ""), default_country_code),
            "message": row.get("message", ""),
            "source": row.get("source", ""),
        }

        # Invalid email is dropped, but the lead survives if it has a valid phone.
        if lead["email"] and not is_valid_email(lead["email"]):
            lead["reject_reason"] = "invalid or disposable email"
            if not lead["phone"]:
                rejected.append(lead)
                continue
            lead["email"] = ""

        if not lead["email"] and not lead["phone"]:
            lead["reject_reason"] = "no valid contact method"
            rejected.append(lead)
            continue

        # Duplicates: email is the primary key, phone the fallback.
        if lead["email"] and lead["email"] in seen_emails:
            lead["reject_reason"] = "duplicate email"
            rejected.append(lead)
            continue
        if not lead["email"] and lead["phone"] in seen_phones:
            lead["reject_reason"] = "duplicate phone"
            rejected.append(lead)
            continue
        if lead["email"]:
            seen_emails.add(lead["email"])
        if lead["phone"]:
            seen_phones.add(lead["phone"])

        score, reasons = score_lead(lead)
        lead.update(score=score, label=label_for(score), reasons="; ".join(reasons))
        clean.append(lead)

    clean.sort(key=lambda item: item["score"], reverse=True)
    return clean, rejected


def write_csv(path: Path, rows: list[dict], fields: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Clean, de-duplicate and score website leads.")
    parser.add_argument("input", help="Path to the leads CSV")
    parser.add_argument("--output-dir", default="output")
    parser.add_argument("--default-country-code", default="", help="e.g. 34 for Spain")
    args = parser.parse_args(argv)

    source = Path(args.input)
    if not source.is_file():
        print(f"File not found: {source}", file=sys.stderr)
        return 1

    rows = read_leads(source)
    clean, rejected = process(rows, args.default_country_code)

    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "leads_clean.csv", clean, ["name", "email", "phone", "message", "source", "score", "label", "reasons"])
    write_csv(out / "leads_rejected.csv", rejected, ["name", "email", "phone", "message", "source", "reject_reason"])

    summary = {
        "total_rows": len(rows),
        "clean": len(clean),
        "rejected": len(rejected),
        "by_label": dict(Counter(item["label"] for item in clean)),
        "rejected_reasons": dict(Counter(item["reject_reason"] for item in rejected)),
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
