"""Rules against over-labelling. They only remove or collapse labels, never add evidence.

Decisions of the model (``check``) are per listed label: a quote, a role, and which label is the main one.
All numbers come from the expert coding of the 228 train policies:

    more than 6 methods     longer than any expert list -> Multiple (codebook: "Multiple (if unspecific)")
    at most 2 instruments   97% of the train policies
    Broad_method (R3)       follows from Specific_method (methods.broad_from_specific, 208 of 228)
"""

from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "category-few-shot"))
import methods  # noqa: E402

INSTRUMENTS, METHODS, TARGET_TYPE = "Instrument_type", "Specific_method", "Target_type"
MULTIPLE, OTHER, TARGET = methods.UNSPECIFIC, "Other", "target"
TARGET_FIELDS = ["Target_type", "Target_year", "Target_amount", "Target_unit", "Target_binding"]
MAX_METHODS, MAX_INSTRUMENTS = 6, 2
ESTABLISHES, ROLES = "this_policy", ["this_policy", "only_mentioned_or_planned", "other_policy", "not_in_text"]
MIN_WORDS, MIN_CJK = 3, 6


def split(value) -> list[str]:
    return list(dict.fromkeys(x.strip() for x in str(value or "").split(";") if x.strip()))


def normalise(text: str) -> str:
    """Letters and digits only, so line breaks, hyphenation and punctuation don't matter."""
    return re.sub(r"[\W_]+", " ", unicodedata.normalize("NFKC", text).casefold()).strip()


def quote_found(quote: str, text: str) -> bool:
    """Is every part of the quote (split at ellipses) in the normalised text?"""
    parts = [p for p in (normalise(x) for x in re.split(r"\.{3,}|…", quote)) if p]
    for part in parts:
        if len(re.findall(r"[぀-ヿ㐀-鿿가-힯]", part)) < MIN_CJK and len(part.split()) < MIN_WORDS:
            return False
        if part not in text and part.replace(" ", "") not in text.replace(" ", ""):
            return False
    return bool(parts)


def candidates(row: dict) -> dict[str, list[str]]:
    """Labels worth checking: fields with several labels, and a coded target."""
    found = {}
    for field, ignore in ((INSTRUMENTS, {OTHER, TARGET}), (METHODS, {MULTIPLE})):
        labels = split(row.get(field))
        if len(labels) > 1:
            found[field] = [x for x in labels if x not in ignore]
    if row.get(TARGET_TYPE) or TARGET in split(row.get(INSTRUMENTS)):
        found[TARGET_TYPE] = [TARGET]
    return {field: labels for field, labels in found.items() if labels}


def supported(decision: dict, label: str) -> bool:
    item = decision.get(label) or {}
    ok = item.get("role") == ESTABLISHES and bool(item.get("found"))
    return ok and (label != TARGET or bool(re.search(r"\d", item.get("quote", ""))))


def apply_rules(row: dict, allowed: dict[str, list[str]]) -> dict:
    """Rules without the model: unknown labels, copied lists, Broad_method (R3)."""
    row = dict(row)
    for field in (INSTRUMENTS, METHODS):
        labels = split(row.get(field))
        known = [x for x in labels if x in allowed[field]]
        row[field] = "; ".join(known or labels)
    if len(split(row[METHODS])) > MAX_METHODS:
        row[METHODS] = MULTIPLE
    row["Broad_method"] = methods.broad_from_specific(row[METHODS]) or row["Broad_method"]
    return row


def apply_check(row: dict, decision: dict, main: dict, allowed: dict[str, list[str]], check_target: bool = True) -> dict:
    """Keep the labels the check supports (at least one per field), then the rules."""
    row = dict(row)
    if decision:
        if check_target and TARGET in decision and not supported(decision, TARGET):
            row.update({f: "" for f in TARGET_FIELDS})
            row[INSTRUMENTS] = "; ".join(x for x in split(row[INSTRUMENTS]) if x != TARGET) or OTHER
        for field in (INSTRUMENTS, METHODS):
            labels = split(row.get(field))
            checked = [x for x in labels if x in decision and x != TARGET]
            if len(labels) < 2 or not checked:
                continue
            kept = [x for x in labels if x not in checked or supported(decision, x)]
            if field == METHODS and any(x != MULTIPLE for x in kept):
                kept = [x for x in kept if x != MULTIPLE]
            if not kept:
                fallback = MULTIPLE if field == METHODS else main.get(field) or OTHER
                kept = [fallback]
            if field == INSTRUMENTS:
                first = [x for x in kept if x == main.get(field)]
                kept = [*first, *(x for x in kept if x not in first)][:MAX_INSTRUMENTS]
            row[field] = "; ".join(kept)
    return apply_rules(row, allowed)
