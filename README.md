# saudi-company-names

Tell whether two spellings of a Saudi or Gulf company name point to the same company. Names can be in Latin or Arabic script. Pure Python, standard library only, MIT.

```
pip install "git+https://github.com/omran-intelligence/saudi-company-names"
```

```python
from saudi_company_names import compare

compare("Al-Zubara Sons Co", "Alzubara Sons Company LLC")
# 'same'
compare("Qamar Nakheel Real Estate", "Qamar Nakheel Development")
# 'question'
compare("Qamar Nakheel Development", "Sahra Bayt Development")
# 'different'
```

All company names in this README, the tests and the demo are invented. [Try the demo in your browser](https://huggingface.co/spaces/omran-intelligence/saudi-company-names).

![The demo comparing Qamar Nakheel Real Estate with Qamar Nakheel Development: possibly the same, check another clue](docs/demo.png)

## The three answers

| `compare()` returns | When | What to do |
|---|---|---|
| `'same'` | The names match word for word once spelling is evened out, or once only the legal form (Co, LLC, PJSC, ذات مسؤولية محدودة...) is set aside. | Treat them as one company. |
| `'question'` | Only the core name matches, after industry words (Real Estate, Development, Holding, للتطوير العقاري...) are also removed. | Check another clue, such as the website or the commercial registration number. Different companies often share a core name. |
| `'different'` | Nothing matches, or the two names share no script. | Treat them as two names. |

A Latin name and an Arabic name are never compared to each other, so `compare("Ofoq Al Rimal Co", "شركة أفق الرمال")` returns `'different'`. If a record holds both spellings, pass them in one string and each script is matched on its own:

```python
compare("Ofoq Al Rimal Co (شركة أفق الرمال)", "شركة أفق الرمال")
# 'same'
```

In Latin script, "Establishment", "Sons", "Group" and "Holding" are not treated as legal forms: an establishment and a company are two registrations, and a holding is not its subsidiary. So `compare("Sahra Bayt Est", "Sahra Bayt Co")` returns `'question'`.

Arabic works differently. مؤسسة (establishment) and مجموعة (group) are dropped like شركة, so they do not separate two names: `compare("مؤسسة أفق الرمال", "شركة أفق الرمال")` returns `'same'`.

## What gets evened out

Latin script:

- case, accents and punctuation; `&` is read as `and`
- the article: `Al-Zubara`, `Al Zubara` and `Alzubara` give the same key
- common spellings of the same Arabic word: `Mohamed`, `Muhammad` and `Mohd`; `Abdul` and `Abd`; `Bin`, `Ben` and `Ibn`; `Co` and `Company`
- initials written apart (`Q N D Holding` and `QND Holding`), and a trailing acronym in brackets (`Qamar Nakheel Holding (QNH)`)

Arabic script:

- the forms of alef (أ إ آ), alef maqsura and ta marbuta, short vowel marks and tatweel
- Eastern Arabic digits, written as Western digits. Numbers are kept, so `86` and `87` stay two names
- words like شركة and مجموعة, and legal tails such as شركة مساهمة مقفلة
- a name that a register printed twice, folded back to one

## See every key

`normalize()` returns each form the comparison uses:

```python
from saudi_company_names import normalize

normalize("Ofoq Al Rimal Co (شركة أفق الرمال)")
# {'input': 'Ofoq Al Rimal Co (شركة أفق الرمال)', 'latin': 'Ofoq Al Rimal Co', 'arabic': 'شركة أفق الرمال',
#  'latin_full': 'ofoq alrimal company', 'latin_legal': 'ofoq alrimal', 'latin_core': 'ofoq alrimal',
#  'arabic_trade_name': 'شركة أفق الرمال', 'arabic_full': 'افق الرمال', 'arabic_core': 'افق الرمال'}
```

`compare()` returns `'same'` when `latin_full`, `latin_legal` or `arabic_full` are equal, and `'question'` when only `latin_core` or `arabic_core` are. An empty key never matches.

The key functions are exported too, for blocking or joining large tables: `name_key_full`, `name_key_legal`, `name_key_core`, `arabic_key_full`, `arabic_key_core`, `arabic_trade_name`, and the word lists `LEGAL_FORMS`, `SUFFIXWORDS`, `AR_LEGAL_WORDS`.

## Limits

- It compares spelling. It does not transliterate, translate or look anything up in a company register.
- The word lists are written for Saudi and Gulf company names. A legal form or industry word that is not on them stays part of the name.
- A `'question'` is a lead, not an answer. Stripping industry words is what makes `Qamar Nakheel Real Estate` and `Qamar Nakheel Development` meet, and they may well be two companies.

## Demo

Try it in your browser: https://huggingface.co/spaces/omran-intelligence/saudi-company-names . It shows the answer, the reason in plain words, and every key side by side. It runs this package in the browser with Pyodide, so nothing you type is sent to a server.

The page lives in `space/` (a static Hugging Face Space). To run it locally: `python3 -m http.server -d space`, then open http://localhost:8000.

The Space ships its own copy of the package. After changing anything under `src/`, run `space/sync.sh`; a test fails while the copy is out of date.

## Tests

```
PYTHONPATH=src python -m unittest discover tests
```

## Licence

MIT. See `LICENSE`.

Made by [Omran Intelligence](https://omranintelligence.com/data/), which tracks Saudi real-estate developers and projects.
