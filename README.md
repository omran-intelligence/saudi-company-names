# saudi-company-names

Normalise and compare Saudi and Gulf company names, written in Latin or Arabic script.
Pure Python, standard library only.

The same company is written many ways: `Al-Zubara Sons Co`, `Alzubara Sons Company LLC`,
`شركة أفق الرمال للتطوير العقاري ذات مسؤولية محدودة`. This package builds keys that let
those spellings find each other, without merging companies that only look alike.

## Usage

```python
from saudi_company_names import normalize, compare

normalize("Ofoq Al Rimal Co (شركة أفق الرمال)")
# {'latin': 'Ofoq Al Rimal Co', 'arabic': 'شركة أفق الرمال', 'latin_full': ..., 'arabic_core': ...}

compare("Al-Zubara Sons Co", "Alzubara Sons Company LLC")        # 'same'
compare("Qamar Nakheel Real Estate", "Qamar Nakheel Development")  # 'question'
compare("Qamar Nakheel Development", "Sahra Bayt Development")    # 'different'
```

### Verdicts

- **same**: the full key, or the key with only the legal form (Co, LLC, PJSC, مساهمة مقفلة...) removed, is identical.
- **question**: only the core key matches, once industry words (Real Estate, Development,
  Holding, للتطوير العقاري...) are removed. Sharing a core key is never proof: check other
  evidence such as a website or a registration number.
- **different**: nothing matches. A Latin name and an Arabic name are not compared by spelling,
  so they always come out `different`.

Lower-level functions are exported too: `name_key_full`, `name_key_legal`, `name_key_core`,
`arabic_key_full`, `arabic_key_core`, `arabic_trade_name`, and the word lists
`LEGAL_FORMS`, `SUFFIXWORDS`, `AR_LEGAL_WORDS`.

## Tests

```
PYTHONPATH=src python -m unittest discover tests
```

## Demo

`app.py` is a small Gradio interface (`pip install -r requirements.txt && python app.py`).

## Licence

MIT. See `LICENSE`.

Built by Omran Intelligence (https://omranintelligence.com), Saudi real-estate data.
