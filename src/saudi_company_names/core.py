"""Name keys for Saudi and Gulf company names, in Latin and Arabic script.

A company is written many ways: "Al-Example Sons Co", "Alexample Sons Group",
"شركة المثال للتطوير العقاري شركة مساهمة مقفلة". This module builds keys that
let those spellings find each other.

Each name gets several keys:

  full   every meaningful word, normalised. Equal full keys: same company.
  legal  full minus the legal form only (Co, LLC, PJSC...). Equal: same company.
  core   also drops industry words (Real Estate, Development, Holding...).
         Equal core keys alone are a QUESTION, never proof: stripping
         "Real Estate" makes "Example Real Estate" and "Example Development"
         collide, and they may well be two different companies.

Pure functions, standard library only.
"""
from __future__ import annotations

import re
import unicodedata

ARABIC = re.compile(r"[؀-ۿݐ-ݿﭐ-﷿ﹰ-﻿]")
LATIN = re.compile(r"[A-Za-z]")
_AR_RUN = re.compile(r"[؀-ۿ][؀-ۿ\s\-–—.,()]*[؀-ۿ]|[؀-ۿ]")

# Articles and connectors: no identity.
STOPWORDS = {"al", "el", "the", "and", "of", "for", "a", "an"}

# Legal and industry words. Removed for the core key only.
SUFFIXWORDS = {
    "co", "coltd", "company", "companies", "corp", "corporation", "inc",
    "ltd", "limited", "llc", "lc", "plc", "jsc", "psc", "wll", "plt",
    # Gulf and international legal forms, one token once initials are glued.
    "pjsc", "pjs", "kscp", "kpsc", "kscc", "ksc", "qsc", "qpsc", "bsc", "sao", "saog",
    "saoc", "cjsc", "ojsc", "sae", "sarl", "spa", "ag", "gmbh", "bv", "nv",
    "pte", "sdn", "bhd", "llp", "lp", "pvt", "cscp", "wl", "private",
    "est", "establishment", "ent", "enterprises", "sons", "bros", "brothers",
    "group", "groups", "holding", "holdings", "int", "intl", "international",
    "real", "estate", "realestate", "realty", "property", "properties",
    "development", "developments", "developer", "developers", "developing",
    "investment", "investments", "invest", "capital", "contracting",
    "trading", "trade", "industries", "industrial", "projects", "project",
    "urban", "city", "cities", "saudi", "arabia", "arabian", "ksa",
    "emirates", "uae", "qatar", "kuwait", "bahrain", "oman", "gcc",
}

# The legal form alone: the part of SUFFIXWORDS that carries no meaning.
# "Establishment", "Sons", "Group" and "Holding" are deliberately absent: an
# establishment and a company are two registrations, and a holding is not
# its subsidiary.
LEGAL_FORMS = {
    "co", "coltd", "company", "companies", "corp", "corporation", "inc",
    "ltd", "limited", "llc", "lc", "plc", "jsc", "psc", "wll", "plt",
    "pjsc", "pjs", "kscp", "kpsc", "kscc", "ksc", "qsc", "qpsc", "bsc",
    "sao", "saog", "saoc", "cjsc", "ojsc", "sae", "sarl", "spa", "ag",
    "gmbh", "bv", "nv", "pte", "sdn", "bhd", "llp", "lp", "pvt", "cscp", "wl",
}
assert LEGAL_FORMS <= SUFFIXWORDS, "a legal form missing from SUFFIXWORDS"

# Transliteration equivalences, token by token. Conservative on purpose:
# only spellings of genuinely the same Arabic word.
TRANSLIT = {
    "mohamed": "mohammad", "mohammed": "mohammad", "muhammad": "mohammad",
    "muhammed": "mohammad", "mohd": "mohammad",
    "abdallah": "abdullah", "abdulla": "abdullah", "abdallh": "abdullah",
    "abdul": "abd", "abdel": "abd", "abdil": "abd",
    "bin": "bn", "ben": "bn", "ibn": "bn",
    "sheikh": "shaikh", "shaykh": "shaikh",
    "hasan": "hassan", "husain": "hussain", "hussein": "hussain",
    "othman": "uthman", "osman": "uthman",
    "makkah": "mecca", "madina": "madinah", "medina": "madinah",
    "jiddah": "jeddah", "jedda": "jeddah",
    "daar": "dar", "altahaluf": "tahaluf",
    # Legal forms written long and short.
    "co": "company", "cos": "company", "corp": "corporation",
    "ltd": "limited", "intl": "international", "int": "international",
    "bros": "brothers", "est": "establishment", "grp": "group",
    "hldg": "holding", "dev": "development", "devt": "development",
}

# --------------------------------------------------------------- Latin side


def strip_diacritics(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(c for c in decomposed if not unicodedata.combining(c))


def is_arabic(text: str) -> bool:
    return bool(ARABIC.search(text or ""))


def clean_name(raw) -> str:
    """Display name: whitespace and invisible characters tidied, nothing else."""
    if raw is None:
        return ""
    text = unicodedata.normalize("NFKC", str(raw))
    text = text.replace("​", "").replace("‎", "").replace("‏", "")
    return re.sub(r"\s+", " ", text).strip(" \t\r\n-–—,;")


def split_bilingual(name: str) -> tuple[str | None, str | None]:
    """(Latin name, Arabic name) from a string that may hold both."""
    text = clean_name(name)
    if not text:
        return None, None
    if not ARABIC.search(text):
        return text, None
    if not LATIN.search(text):
        return None, text
    arabic = " ".join(m.group(0).strip(" -–—.,()") for m in _AR_RUN.finditer(text))
    latin = _AR_RUN.sub("", text)
    latin = re.sub(r"[\|/•]+\s*$", "", latin).strip(" ()[]|-–—,.")
    latin = re.sub(r"\(\s*\)", "", latin).strip(" ()[]|-–—,.")
    return (latin or None), (arabic.strip() or None)


# A trailing acronym in brackets repeats the name, it does not add to it.
# Counts only when at least two letters are capitals: "(XYZ)" goes,
# "(Alexample)" is a second name and stays.
TRAILING_ACRONYM = re.compile(r"\s*\(\s*([A-Za-z][A-Za-z0-9&.\-]{1,7})\s*\)\s*$")


def _strip_trailing_acronym(text: str) -> str:
    match = TRAILING_ACRONYM.search(text)
    if match and sum(1 for c in match.group(1) if c.isupper()) >= 2:
        return text[:match.start()]
    return text


def _glue_initials(tokens: list[str]) -> list[str]:
    """A run of two or more single letters is one acronym: "A B C" -> "abc"."""
    glued, run = [], []
    for tok in tokens + [""]:
        if len(tok) == 1 and tok.isalnum():
            run.append(tok)
            continue
        if run:
            glued.append("".join(run) if len(run) > 1 else run[0])
            run = []
        if tok:
            glued.append(tok)
    return glued


def _tokens(name: str) -> list[str]:
    text = _strip_trailing_acronym(clean_name(name))
    text = strip_diacritics(text).lower()
    text = text.replace("&", " and ")
    # Glue the article to the word ("Al-Foo", "Al Foo" -> "alfoo") rather than
    # splitting it off: splitting has to guess where the article ends.
    text = re.sub(r"\b(al|el)[-‐'’ ]+([a-z])", r"\1\2", text)
    # An apostrophe inside a word closes it: "Ta'meer" is "Tameer".
    text = re.sub(r"(?<=[a-z])['’ʼ`](?=[a-z])", "", text)
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    out = []
    for tok in text.split():
        tok = TRANSLIT.get(tok, tok)
        if tok and tok not in STOPWORDS:
            out.append(tok)
    return _glue_initials(out)


def name_key_full(name: str) -> str:
    """Every meaningful word, normalised."""
    return " ".join(_tokens(name))


def name_key_legal(name: str) -> str:
    """Full key minus the legal form, nothing else."""
    return " ".join(t for t in _tokens(name) if t not in LEGAL_FORMS)


def name_key_core(name: str) -> str:
    """Full key minus legal and industry words. A match here is a question.

    May be empty ("Saudi Real Estate Co"); an empty key never matches.
    """
    return " ".join(t for t in _tokens(name) if t not in SUFFIXWORDS)


# -------------------------------------------------------------- Arabic side

# "company", "group", "establishment" and connectors, matched after normalising.
AR_STOPWORDS = {"شركه", "مجموعه", "مؤسسه", "ال", "و", "في", "من", "علي", "لل",
                "الشركه", "المجموعه", "المؤسسه"}

# Eastern Arabic and Persian digits folded to Western ones.
AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")

# Legal form words, written already normalised (ta marbuta as ha, alef unified).
AR_LEGAL_WORDS = {
    "مساهمه", "مقفله", "محدوده", "مسئوليه", "مسؤوليه", "ذات", "شخص", "واحد",
    "غير", "مدرجه", "مدرج", "تضامن", "بسيطه", "توصيه", "فرديه", "مهنيه",
    "اجنبيه", "مختلطه", "خاصه", "عامه", "المحدوده", "المساهمه", "وشركاه",
    "وشركاؤه", "واولاده", "واخوانه", "اولاد", "اخوان", "بنو", "ابناء",
}

# What the company does. Dropped for the core key only.
AR_INDUSTRY_WORDS = {
    "العقاريه", "عقاريه", "للعقارات", "العقارات", "عقارات", "العقاري", "عقاري",
    "للتطوير", "التطوير", "تطوير", "والتطوير", "العمراني", "العمرانيه",
    "للاستثمار", "الاستثمار", "استثمار", "والاستثمار", "الاستثماريه", "استثماريه",
    "للمقاولات", "المقاولات", "مقاولات", "للتنميه", "التنميه", "تنميه",
    "القابضه", "قابضه", "التجاريه", "تجاريه", "للتجاره", "التجاره",
    "الصناعيه", "صناعيه", "للصناعه", "الصناعه", "للاسكان", "الاسكان", "اسكان",
    "السعوديه", "سعوديه", "العربيه", "عربيه", "الوطنيه", "وطنيه",
    "للمشاريع", "المشاريع", "مشاريع", "للخدمات", "الخدمات", "خدمات",
    "والمقاولات", "والتجاره", "والصناعه", "للانشاءات", "الانشاءات", "انشاءات",
}

# Where the legal tail starts.
_AR_LEGAL_HEAD = ("شركه مساهمه", "شركه شخص", "شركه ذات", "مساهمه مقفله",
                  "مساهمه غير", "ذات مسئوليه", "ذات مسؤوليه", "شركه تضامن",
                  "شركه توصيه", "مساهمه سعوديه", "شركه محدوده")

_HARAKAT = re.compile(r"[ً-ْـ]")
_LETTERS = str.maketrans("أإآٱىۀةڤ", "اااايههف")


def arabic_key(name: str) -> str:
    """NFKC, alef/ya/ta marbuta unified, marks and tatweel dropped.

    Numbers are kept (and Eastern digits written Western): "Example 86" and
    "Example 87" must stay two names.
    """
    text = unicodedata.normalize("NFKC", str(name or "")).translate(AR_DIGITS)
    text = _HARAKAT.sub("", text)
    text = text.translate(_LETTERS)
    text = re.sub(r"[^؀-ۿ0-9\s]", " ", text)
    return " ".join(w for w in text.split() if w not in AR_STOPWORDS)


def _ar_norm_word(word: str) -> str:
    """arabic_key for one word, dropping nothing, so positions stay aligned."""
    text = unicodedata.normalize("NFKC", str(word or "")).translate(AR_DIGITS)
    text = _HARAKAT.sub("", text)
    text = text.translate(_LETTERS)
    return re.sub(r"[^؀-ۿ0-9]", "", text)


def arabic_trade_name(raw) -> str:
    """Readable Arabic name: no legal tail, and no name printed twice.

    Some registers print "<name> <legal form> <name> <legal form>"; that is
    one company, folded back to one name.
    """
    text = unicodedata.normalize("NFKC", str(raw or "")).strip()
    text = _HARAKAT.sub("", text)
    text = re.sub(r"\s+", " ", text)
    if not text:
        return ""
    words = text.split()
    norm = [_ar_norm_word(w) for w in words]

    # Fold duplication: the tail repeats the head, possibly minus a leading "شركة".
    for cut in range(2, len(words)):
        head, tail = norm[:cut], norm[cut:]
        if not tail:
            break
        # Words that normalise to nothing (a dash, a Latin letter) prove nothing.
        if not all(head):
            continue
        if tail == head or tail == head[1:]:
            words, norm = words[:cut], norm[:cut]
            break

    # Cut the legal tail where it starts.
    for i in range(1, len(norm) - 1):
        if f"{norm[i]} {norm[i + 1]}" in _AR_LEGAL_HEAD:
            words, norm = words[:i], norm[:i]
            break

    # A trailing legal or company word goes.
    while len(words) > 1 and (norm[-1] in AR_LEGAL_WORDS or norm[-1] in AR_STOPWORDS):
        words, norm = words[:-1], norm[:-1]
    return " ".join(words).strip()


def arabic_key_full(name: str) -> str:
    """Arabic key of the trade name, minus the legal form."""
    base = arabic_key(arabic_trade_name(name))
    return " ".join(w for w in base.split() if w not in AR_LEGAL_WORDS)


def arabic_key_core(name: str) -> str:
    """Full Arabic key minus industry words. A match here is a question.

    Falls back to the full key when stripping empties it.
    """
    full = arabic_key_full(name)
    core = " ".join(w for w in full.split() if w not in AR_INDUSTRY_WORDS)
    return core if core else full
