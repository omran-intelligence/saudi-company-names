"""Public API: normalize() and compare()."""
from __future__ import annotations

from .core import (arabic_key_core, arabic_key_full, arabic_trade_name,
                   clean_name, name_key_core, name_key_full, name_key_legal,
                   split_bilingual)

SAME, QUESTION, DIFFERENT = "same", "question", "different"


def normalize(name: str) -> dict:
    """All forms of a name. Latin and Arabic parts are keyed separately."""
    latin, arabic = split_bilingual(name)
    return {
        "input": clean_name(name),
        "latin": latin,
        "arabic": arabic,
        "latin_full": name_key_full(latin) if latin else "",
        "latin_legal": name_key_legal(latin) if latin else "",
        "latin_core": name_key_core(latin) if latin else "",
        "arabic_trade_name": arabic_trade_name(arabic) if arabic else "",
        "arabic_full": arabic_key_full(arabic) if arabic else "",
        "arabic_core": arabic_key_core(arabic) if arabic else "",
    }


def _eq(a: str, b: str) -> bool:
    return bool(a) and a == b


def compare(a: str, b: str) -> str:
    """'same', 'question' or 'different'.

    same      full or legal-form-stripped keys are equal (same script).
    question  only the core keys are equal. Sharing a core key alone is a
              question for a human or for other evidence (website, registry
              number), never proof.
    different nothing matches, or the two names share no script (a Latin
              name and an Arabic name cannot be compared by spelling).
    """
    na, nb = normalize(a), normalize(b)
    if (_eq(na["latin_full"], nb["latin_full"])
            or _eq(na["latin_legal"], nb["latin_legal"])
            or _eq(na["arabic_full"], nb["arabic_full"])):
        return SAME
    if _eq(na["latin_core"], nb["latin_core"]) or _eq(na["arabic_core"], nb["arabic_core"]):
        return QUESTION
    return DIFFERENT
