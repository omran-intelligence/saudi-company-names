---
title: Saudi company name matcher
emoji: 🏢
colorFrom: green
colorTo: gray
sdk: static
app_file: index.html
pinned: false
license: mit
short_description: Match Saudi company names in English or Arabic
---

# Saudi company name matcher

Paste two spellings of a company name, in English or Arabic, and see whether they point to the same company. The answer is one of three: same company, possibly the same (only the core name matches, so check another clue), or different companies.

The page runs the [saudi-company-names](https://github.com/omran-intelligence/saudi-company-names) Python package (MIT) in your browser with Pyodide. Nothing you type is sent to a server. To use the package on your own data:

```
pip install "git+https://github.com/omran-intelligence/saudi-company-names"
```

Made by [Omran Intelligence](https://omranintelligence.com/data/), Saudi real-estate data.
