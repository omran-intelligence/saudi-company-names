"""Saudi company name matcher: the Gradio demo published as a Hugging Face Space.

The package is vendored next to this file by sync.sh, so the Space installs
nothing but Gradio. Run locally with: python app.py
"""
from __future__ import annotations

from html import escape

import gradio as gr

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


CSS = """
:root {
  --scn-same-bg: oklch(0.955 0.035 160); --scn-same-ink: oklch(0.36 0.08 160); --scn-same-line: oklch(0.82 0.07 160);
  --scn-q-bg: oklch(0.965 0.045 85); --scn-q-ink: oklch(0.40 0.08 65); --scn-q-line: oklch(0.83 0.09 80);
  --scn-diff-bg: oklch(0.965 0.004 250); --scn-diff-ink: oklch(0.30 0.01 250); --scn-diff-line: oklch(0.86 0.005 250);
  --scn-match-bg: oklch(0.955 0.035 160);
  --scn-muted: oklch(0.48 0.015 250);
}
.dark {
  --scn-same-bg: oklch(0.29 0.045 160); --scn-same-ink: oklch(0.90 0.07 160); --scn-same-line: oklch(0.45 0.07 160);
  --scn-q-bg: oklch(0.30 0.045 80); --scn-q-ink: oklch(0.92 0.08 85); --scn-q-line: oklch(0.50 0.08 80);
  --scn-diff-bg: oklch(0.27 0.006 250); --scn-diff-ink: oklch(0.93 0.005 250); --scn-diff-line: oklch(0.42 0.008 250);
  --scn-match-bg: oklch(0.29 0.045 160);
  --scn-muted: oklch(0.76 0.012 250);
}
.gradio-container { max-width: 880px !important; margin: 0 auto !important; }
.scn-html .html-container { padding: 0 !important; }
.scn-title h1 { font-size: 1.75rem; font-weight: 650; margin: 0 0 0.35rem; text-wrap: balance; }
.scn-title p { font-size: 1.0625rem; margin: 0; max-width: 62ch; color: var(--body-text-color); }
.scn-names textarea { unicode-bidi: plaintext; text-align: start; font-size: 1.0625rem !important; }
.scn-verdict { border: 1px solid; border-radius: 6px; padding: 1.1rem 1.25rem; }
.scn-verdict p { margin: 0; }
.scn-headline { font-size: 1.6rem; font-weight: 650; line-height: 1.2; text-wrap: balance; }
.scn-reason { margin-top: 0.5rem !important; font-size: 1.0625rem; line-height: 1.55; max-width: 68ch; }
.scn-code { margin-top: 0.75rem !important; font-size: 0.875rem; opacity: 0.85; }
.scn-code code { font-size: 0.875rem; background: none; padding: 0; }
.scn-key { font-weight: 600; overflow-wrap: anywhere; }
.scn-same { background: var(--scn-same-bg); color: var(--scn-same-ink); border-color: var(--scn-same-line); }
.scn-question { background: var(--scn-q-bg); color: var(--scn-q-ink); border-color: var(--scn-q-line); }
.scn-different { background: var(--scn-diff-bg); color: var(--scn-diff-ink); border-color: var(--scn-diff-line); }
.scn-empty { border-style: dashed; border-color: var(--border-color-primary); color: var(--body-text-color); }
.scn-empty .scn-headline { font-size: 1.25rem; }
.prose table.scn-forms { width: 100%; border-collapse: collapse; font-size: 0.9375rem; border: 0; margin: 0; }
.prose .scn-forms th, .prose .scn-forms td { text-align: start; vertical-align: top; padding: 0.5rem 0.6rem;
  border: 0; border-bottom: 1px solid var(--border-color-primary); overflow-wrap: break-word; background: none; }
.prose .scn-forms tr { border: 0; }
.scn-forms thead th { font-weight: 600; font-size: 0.875rem; }
.scn-forms tbody th { font-weight: 500; width: 34%; }
.scn-forms td[dir="rtl"] { text-align: right; font-size: 1.0625rem; }
.prose .scn-forms .scn-row-match > * { background: var(--scn-match-bg); }
.scn-match { display: inline-block; font-size: 0.75rem; font-weight: 600; padding: 0 0.4rem;
  border-radius: 4px; border: 1px solid var(--scn-same-line); color: var(--scn-same-ink); background: var(--scn-same-bg); }
.scn-none, .scn-muted { color: var(--scn-muted); }
.scn-muted { font-size: 0.875rem; margin: 0.6rem 0 0; }
.scn-notes { font-size: 0.9375rem; line-height: 1.55; }
.scn-notes ul { margin: 0.25rem 0 0; padding-inline-start: 1.2rem; }
.scn-notes li { margin: 0.2rem 0; }
.scn-footer { font-size: 0.875rem; color: var(--scn-muted); border-top: 1px solid var(--border-color-primary);
  padding-top: 0.75rem; margin-top: 0.5rem; }
.scn-footer a { color: inherit; padding: 0; text-decoration: underline; text-underline-offset: 2px; }
@media (max-width: 480px) {
  .scn-title h1 { font-size: 1.45rem; }
  .scn-headline { font-size: 1.35rem; }
  .scn-verdict { padding: 0.9rem 1rem; }
}
@media (max-width: 560px) {
  /* Each row becomes a label line over two columns, A and B. */
  .prose .scn-forms thead { display: none; }
  .prose .scn-forms tr { display: grid; grid-template-columns: 1fr 1fr; border: 0;
    border-bottom: 1px solid var(--border-color-primary); }
  .prose .scn-forms tbody th { grid-column: 1 / -1; width: auto; border: 0; padding-bottom: 0.1rem; }
  .prose .scn-forms td { border: 0; }
  .prose .scn-forms td::before { content: attr(data-col); display: block; font-size: 0.75rem;
    color: var(--scn-muted); direction: ltr; text-align: start; }
}
"""

THEME = gr.themes.Default(
    primary_hue=gr.themes.colors.emerald,
    neutral_hue=gr.themes.colors.slate,
    radius_size=gr.themes.sizes.radius_sm,
    font=["system-ui", "-apple-system", "Segoe UI", "Noto Sans Arabic", "Tahoma", "sans-serif"],
    font_mono=["ui-monospace", "SFMono-Regular", "Menlo", "Consolas", "monospace"],
).set(
    # Darker fill than the default so white button text stays readable (WCAG AA).
    button_primary_background_fill="*primary_700",
    button_primary_background_fill_hover="*primary_800",
    button_primary_background_fill_dark="*primary_700",
    button_primary_background_fill_hover_dark="*primary_600",
)

FIRST_A, FIRST_B = EXAMPLES[0][1], EXAMPLES[0][2]

with gr.Blocks(title="Saudi company name matcher") as demo:
    gr.HTML(
        elem_classes="scn-html", value=
        '<div class="scn-title"><h1>Saudi company name matcher</h1>'
        "<p>Paste two spellings of a company name, in English or Arabic, to see whether "
        "they point to the same company.</p></div>"
    )
    with gr.Row(equal_height=True):
        name_a = gr.Textbox(label="Company name A", value=FIRST_A, placeholder="e.g. Al-Zubara Sons Co",
                            max_lines=1, min_width=260, elem_classes="scn-names")
        name_b = gr.Textbox(label="Company name B", value=FIRST_B, placeholder="e.g. شركة أفق الرمال",
                            max_lines=1, min_width=260, elem_classes="scn-names")
    button = gr.Button("Compare names", variant="primary")
    verdict = gr.HTML(verdict_html(FIRST_A, FIRST_B), elem_classes="scn-html")
    with gr.Accordion("How each name was read", open=False):
        forms = gr.HTML(forms_html(FIRST_A, FIRST_B), elem_classes="scn-html")

    gr.Examples(
        examples=[[a, b] for _, a, b in EXAMPLES],
        example_labels=[label for label, _, _ in EXAMPLES],
        inputs=[name_a, name_b],
        outputs=[verdict, forms],
        fn=run,
        run_on_click=True,
        cache_examples=False,
        label="Examples (all names invented)",
    )

    gr.HTML(
        elem_classes="scn-html", value=
        '<div class="scn-notes"><strong>Limits</strong><ul>'
        "<li>It compares spelling only. A Latin name is never matched to its Arabic form "
        "unless both spellings sit in the same box.</li>"
        "<li>A shared core name is a lead, not proof. Check the website or the commercial "
        "registration number.</li>"
        "<li>The word lists (legal forms, industry words, spelling variants) are written for "
        "Saudi and Gulf company names.</li>"
        "</ul></div>"
    )
    gr.HTML(
        elem_classes="scn-html", value=
        f'<div class="scn-footer">Made by <a href="{SITE_URL}" target="_blank" rel="noopener">'
        "Omran Intelligence</a>, Saudi real-estate data. The matcher is an MIT-licensed Python "
        f'package: <a href="{REPO_URL}" target="_blank" rel="noopener">source on GitHub</a>.</div>'
    )

    for trigger in (button.click, name_a.submit, name_b.submit):
        trigger(run, inputs=[name_a, name_b], outputs=[verdict, forms], show_progress="hidden")

if __name__ == "__main__":
    demo.launch(theme=THEME, css=CSS)
