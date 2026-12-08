"""Saudi company name matcher: the HTML shown by the demo page (index.html).

Pure Python, no dependency. index.html runs this file and the vendored package
in the visitor's browser with Pyodide, so the page needs no server.
"""
from __future__ import annotations

from html import escape

from saudi_company_names import DIFFERENT, QUESTION, SAME, compare, normalize

REPO_URL = "https://github.com/omran-intelligence/saudi-company-names"
SITE_URL = "https://omranintelligence.com/data/"

HEADLINES = {
    SAME: "Same company",
    QUESTION: "Possibly the same: check another clue",
    DIFFERENT: "Different companies",
}

# (example label, name A, name B). All company names are invented.
EXAMPLES = [
    ("Latin, legal form differs", "Al-Zubara Sons Co", "Alzubara Sons Company LLC"),
    ("Arabic, legal form differs",
     "شركة أفق الرمال للتطوير العقاري ذات مسؤولية محدودة", "شركة أفق الرمال للتطوير العقاري"),
    ("Only the core name matches", "Qamar Nakheel Real Estate", "Qamar Nakheel Development"),
    ("Two different companies", "Qamar Nakheel Development", "Sahra Bayt Development"),
    ("Latin against Arabic", "Ofoq Al Rimal Co", "شركة أفق الرمال"),
    ("Both spellings in one box", "Ofoq Al Rimal Co (شركة أفق الرمال)", "شركة أفق الرمال"),
]

# Rows of the "how each name was read" table: (normalize() field, plain label, script).
FORM_ROWS = [
    ("latin", "Latin part", "latin"),
    ("latin_full", "All words, normalised", "latin"),
    ("latin_legal", "Without the legal form", "latin"),
    ("latin_core", "Core name (no legal or industry words)", "latin"),
    ("arabic", "Arabic part", "arabic"),
    ("arabic_trade_name", "Arabic trade name", "arabic"),
    ("arabic_full", "Arabic, without the legal form", "arabic"),
    ("arabic_core", "Arabic core name (no industry words)", "arabic"),
]

MATCHED_FIELDS = {"latin_full", "latin_legal", "latin_core", "arabic_full", "arabic_core"}


def _key(text: str) -> str:
    """A normalised key, isolated so Arabic keeps its direction inside English text."""
    return f'<bdi class="scn-key" dir="auto">{escape(text)}</bdi>'


def _words_list(words: list[str]) -> str:
    return _key(" ".join(words))


def _dropped(longer: str, shorter: str) -> list[str]:
    """Words of a key that the next, stricter key removed."""
    kept = shorter.split()
    return [w for w in longer.split() if w not in kept]


def _scripts(n: dict) -> set[str]:
    return {s for s in ("latin", "arabic") if n[s]}


def _no_letters(na: dict, nb: dict) -> str | None:
    """'Name A', 'Name B' or 'Neither name' when normalize() kept no letters, else None."""
    a_empty, b_empty = not _scripts(na), not _scripts(nb)
    if a_empty and b_empty:
        return "Neither name"
    if a_empty:
        return "Name A"
    if b_empty:
        return "Name B"
    return None


def explain(a: str, b: str) -> tuple[str, str, str]:
    """(verdict, headline, one-sentence reason), read off the real normalize() keys."""
    na, nb = normalize(a), normalize(b)
    verdict = compare(a, b)
    empty = _no_letters(na, nb)
    if empty:
        return (verdict, f"{empty} has no letters to compare",
                "Only punctuation or symbols are left once the name is cleaned up. "
                "Type a company name in Latin letters or Arabic.")

    def eq(field: str) -> bool:
        return bool(na[field]) and na[field] == nb[field]

    if verdict == SAME:
        if eq("latin_full"):
            reason = (f"Both names read {_key(na['latin_full'])} once spelling variants, "
                      "punctuation and words like “Al” and “The” are evened out.")
        elif eq("latin_legal"):
            gone = _dropped(na["latin_full"], na["latin_legal"]) + _dropped(nb["latin_full"], nb["latin_legal"])
            reason = (f"Both names read {_key(na['latin_legal'])} once the legal form "
                      f"({_words_list(list(dict.fromkeys(gone)))}) is set aside.")
        else:
            reason = (f"Both Arabic names read {_key(na['arabic_full'])} once the legal form "
                      "and words like شركة are set aside.")
        return verdict, HEADLINES[SAME], reason

    if verdict == QUESTION:
        field, full = ("latin_core", "latin_legal") if eq("latin_core") else ("arabic_core", "arabic_full")
        gone_a, gone_b = _dropped(na[full], na[field]), _dropped(nb[full], nb[field])
        removed = []
        if gone_a:
            removed.append(f"{_words_list(gone_a)} from A")
        if gone_b:
            removed.append(f"{_words_list(gone_b)} from B")
        how = f" after removing {' and '.join(removed)}" if removed else ""
        reason = (f"Only the core name {_key(na[field])} matches{how}. Different companies "
                  "often share a core name, so compare the website or the commercial "
                  "registration number before treating them as one.")
        return verdict, HEADLINES[QUESTION], reason

    # Different. Explain the most useful reason first.
    sa, sb = _scripts(na), _scripts(nb)
    if not (sa & sb):
        which = {"latin": "Latin letters", "arabic": "Arabic"}
        reason = (f"Name A is written in {which[sorted(sa)[0]]} and name B in "
                  f"{which[sorted(sb)[0]]}. The tool compares spelling, so it cannot match "
                  "a name to its transliteration. If you have both spellings of a company, "
                  "put them in the same box, like the last example below.")
        return verdict, "No match: one name is Latin, the other Arabic", reason

    parts = []
    for s in ("latin", "arabic"):
        if s in sa and s in sb:
            ca, cb = na[f"{s}_core"], nb[f"{s}_core"]
            if not ca or not cb:
                empty = "either name" if not (ca or cb) else ("name A" if not ca else "name B")
                parts.append(f"Once legal and industry words are removed, nothing is left of "
                             f"{empty}, so there is no core name to compare.")
            else:
                parts.append(f"Even the core names differ: {_key(ca)} and {_key(cb)}.")
    return verdict, HEADLINES[DIFFERENT], " ".join(parts)


def _filled(a: str, b: str) -> bool:
    return bool((a or "").strip()) and bool((b or "").strip())


def verdict_html(a: str, b: str) -> str:
    if not _filled(a, b):
        return ('<div class="scn-verdict scn-empty" role="status">'
                '<p class="scn-headline">Add two names to compare</p>'
                '<p class="scn-reason">Type or paste a company name in each box, in English '
                'or Arabic, or pick an example below.</p></div>')
    verdict, headline, reason = explain(a, b)
    if _no_letters(normalize(a), normalize(b)):
        return ('<div class="scn-verdict scn-empty" role="status">'
                f'<p class="scn-headline">{escape(headline)}</p>'
                f'<p class="scn-reason">{reason}</p></div>')
    return (f'<div class="scn-verdict scn-{verdict}" role="status">'
            f'<p class="scn-headline">{escape(headline)}</p>'
            f'<p class="scn-reason">{reason}</p>'
            f'<p class="scn-code"><code>compare(a, b)</code> returns <code>"{verdict}"</code></p>'
            "</div>")


def _cell(value: str | None, script: str, col: str) -> str:
    if not value:
        return f'<td class="scn-none" data-col="{col}">none</td>'
    if script == "arabic":
        return f'<td dir="rtl" lang="ar" data-col="{col}">{escape(value)}</td>'
    return f'<td data-col="{col}">{escape(value)}</td>'


def forms_html(a: str, b: str) -> str:
    if not _filled(a, b):
        return '<p class="scn-muted">The normalised forms appear here once both names are filled in.</p>'
    na, nb = normalize(a), normalize(b)
    present = _scripts(na) | _scripts(nb)
    if not present:
        return '<p class="scn-muted">Neither name has letters left once it is cleaned up.</p>'
    rows = []
    for field, label, script in FORM_ROWS:
        if script not in present:
            continue
        match = field in MATCHED_FIELDS and na[field] and na[field] == nb[field]
        tag = ' <span class="scn-match">match</span>' if match else ""
        rows.append(f'<tr{" class=scn-row-match" if match else ""}><th scope="row">{label}{tag}</th>'
                    f"{_cell(na[field], script, 'Name A')}{_cell(nb[field], script, 'Name B')}</tr>")
    return ('<table class="scn-forms"><thead><tr><th scope="col"></th>'
            '<th scope="col">Name A</th><th scope="col">Name B</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table>'
            f'<p class="scn-muted">The verdict reads {_used_rows(present)}. '
            'A match on a core name alone is only a lead.</p>')


def _used_rows(present: set[str]) -> str:
    """Which table rows compare() reads, in words, for the scripts on screen."""
    parts = []
    if "latin" in present:
        parts.append("the last three Latin rows")
    if "arabic" in present:
        parts.append("the last two Arabic rows")
    return " and ".join(parts)


def run(a: str, b: str) -> tuple[str, str]:
    return verdict_html(a, b), forms_html(a, b)
