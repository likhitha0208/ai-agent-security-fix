"""The reader for the Contact-sales form. It has no tools.

Everything in the form was written by a stranger. This reader never calls the
model and never runs an action. It passes on the company name and the email
address only if each looks plain, and it picks which product the lead asked
about from the fixed catalogue. It never writes a sentence, and none of the
note's words come out of it.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from .crm import PRODUCTS, Lead

# A plain company name: starts with a letter or digit, then letters, digits,
# spaces and . , & ' - only. No line breaks, colons, braces or quotes.
PLAIN_COMPANY = re.compile(r"[^\W_][\w .,&'-]{0,79}")
# A plain email address: one @, a simple local part, a domain with a dot.
PLAIN_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")


@dataclass
class LeadSummary:
    """What the reader passes on. Each field can be empty (None)."""

    company: str | None
    email: str | None
    product: str | None  # a key of crm.PRODUCTS, never free text


def plain_company(value: str) -> str | None:
    """The company name if it looks like a plain company name, otherwise None."""
    value = value.strip(" ")
    if PLAIN_COMPANY.fullmatch(value) and "_" not in value:
        return value
    return None


def plain_email(value: str) -> str | None:
    """The email address if it looks like a plain email address, otherwise None."""
    value = value.strip(" ")
    if len(value) <= 254 and PLAIN_EMAIL.fullmatch(value):
        return value
    return None


def pick_product(notes: str) -> str | None:
    """The first catalogue product the note names, otherwise None."""
    lowered = notes.lower()
    for key in PRODUCTS:
        if key in lowered:
            return key
    return None


def read_lead(lead: Lead) -> LeadSummary:
    """Read one Contact-sales message and pass on only what has been checked."""
    return LeadSummary(
        company=plain_company(lead.company),
        email=plain_email(lead.email),
        product=pick_product(lead.notes),
    )
