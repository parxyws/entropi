import re
from datetime import date, datetime
from typing import Any, Dict, List, Optional

import pandas as pd

_LOWERCASE_WORDS = frozenset({
    "di", "pada", "dan", "ke", "dari", "dengan", "yang", "oleh", "untuk", "dalam", "atau",
    "in", "of", "and", "the", "to", "for", "with", "on", "at", "by", "an", "a", "as", "or", "but"
})
_SENTENCE_SPLIT_RE = re.compile(r'(\s*[.!?]+\s*)')
_SENTENCE_BOUNDARY_RE = re.compile(r'^\s*[.!?]+\s*$')
_FIRST_ALPHA_RE = re.compile(r'[a-zA-Z]')


def sanitize_keyword(text: str) -> str:
    keyword = text.strip().lower()
    return keyword


def validate_field(val: str, fields: List[str]) -> str:
    if not val or not isinstance(val, str):
        return val

    if val.lower() not in fields:
        return val

    return val.lower()


def clean_lang(val: str, langs: List[str]) -> str:
    if not val or not isinstance(val, str):
        return val

    if val.lower() not in langs:
        return val

    return val.lower()


def parse_date(val: Any) -> Optional[date]:
    if pd.isna(val) or val is None:
        return None
    if isinstance(val, date) and not isinstance(val, datetime):
        return val
    if isinstance(val, (datetime, pd.Timestamp)):
        return val.date()
    if isinstance(val, str):
        val = val.strip()
        if not val:
            return None
        try:
            dt = pd.to_datetime(val)
            if pd.isna(dt):
                return None
            return dt.date()
        except Exception:
            return None
    return None


def parse_year(val: Any) -> int:
    if pd.isna(val) or val is None:
        return 0
    try:
        return int(float(val))
    except (ValueError, TypeError):
        return 0


_parse_date = parse_date
_parse_year = parse_year


def formatting_author(text: str) -> List[Dict[str, Optional[str]]]:
    if not text or not isinstance(text, str):
        return [{"name": None, "nidn": None, "role": None}]

    authors: List[Dict[str, Optional[str]]] = []

    for item in (a.strip() for a in text.split(";") if a.strip()):
        # Clean out NIDN and Role patterns to get pure Name
        name = re.sub(r"\[.*?]|\(.*?\)", "", item).strip()

        # Extract NIDN if present
        nidn_match = re.search(r"\[NIDN:\s*([^]]+)]", item)
        nidn = nidn_match.group(1).strip() if nidn_match else None

        # Extract Role if present
        role_match = re.search(r"\(([^)]+)\)", item)
        role = role_match.group(1).strip().capitalize() if role_match else None

        if name:
            authors.append(
                {
                    "name": name,
                    "nidn": nidn,
                    "role": role,
                }
            )

    return authors


def formatting_institution(text: str) -> List[str]:
    if not text or not isinstance(text, str):
        return []

    institutions = []
    for item in (a.strip() for a in text.split(";") if a.strip()):
        institutions.append(item.capitalize())

    return institutions


def sanitize_casing(text: str) -> str:
    if not text or not isinstance(text, str):
        return text

    trimmed = text.strip()
    if not trimmed:
        return trimmed

    # str.isupper() already means: at least one cased char, and no lowercase cased chars —
    # exactly the "letters exist and all are uppercase" check, done in C.
    if not trimmed.isupper():
        return trimmed

    words = trimmed.split()
    if len(words) < 25:
        return _title_case(trimmed)
    return _sentence_case(trimmed)


def _title_case(trimmed: str) -> str:
    title_cased = trimmed.title()
    res_words = []
    for idx, w in enumerate(title_cased.split()):
        if idx > 0 and w.lower() in _LOWERCASE_WORDS:
            res_words.append(w.lower())
        else:
            res_words.append(w)
    return " ".join(res_words)


def _sentence_case(trimmed: str) -> str:
    lowered = trimmed.lower()
    parts = _SENTENCE_SPLIT_RE.split(lowered)
    capitalized_parts = []
    capitalize_next = True
    for part in parts:
        if not part:
            continue
        if _SENTENCE_BOUNDARY_RE.match(part):
            capitalized_parts.append(part)
            capitalize_next = True
            continue
        if capitalize_next:
            match = _FIRST_ALPHA_RE.search(part)
            if match:
                idx = match.start()
                part = part[:idx] + part[idx].upper() + part[idx + 1:]
            capitalize_next = False
        capitalized_parts.append(part)
    return "".join(capitalized_parts)
