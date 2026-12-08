"""Normalise and compare Saudi and Gulf company names, in Latin and Arabic."""
from .api import DIFFERENT, QUESTION, SAME, compare, normalize
from .core import (AR_LEGAL_WORDS, LEGAL_FORMS, SUFFIXWORDS, arabic_key_core,
                   arabic_key_full, arabic_trade_name, name_key_core,
                   name_key_full, name_key_legal)

__version__ = "0.1.0"
__all__ = ["normalize", "compare", "SAME", "QUESTION", "DIFFERENT",
           "name_key_full", "name_key_legal", "name_key_core",
           "arabic_key_full", "arabic_key_core", "arabic_trade_name",
           "LEGAL_FORMS", "SUFFIXWORDS", "AR_LEGAL_WORDS"]
