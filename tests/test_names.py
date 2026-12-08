# All company names below are invented.
import unittest

from saudi_company_names import (compare, normalize, name_key_core,
                                 name_key_full, name_key_legal,
                                 arabic_key_full, arabic_trade_name)


class LatinKeys(unittest.TestCase):
    def test_article_spellings_meet(self):
        self.assertEqual(name_key_full("Al-Zubara Sons Co"), name_key_full("Alzubara Sons Company"))
        self.assertEqual(name_key_full("Al Zubara Sons Co."), name_key_full("Al-Zubara Sons Co"))

    def test_legal_form_dropped(self):
        self.assertEqual(name_key_legal("Qamar Nakheel Development LLC"),
                         name_key_legal("Qamar Nakheel Development"))

    def test_core_strips_industry(self):
        self.assertEqual(name_key_core("Qamar Nakheel Real Estate Development Co"), "qamar nakheel")

    def test_core_can_be_empty(self):
        self.assertEqual(name_key_core("Saudi Real Estate Co"), "")

    def test_initials_glued_and_acronym_dropped(self):
        self.assertEqual(name_key_full("Q N D Holding"), name_key_full("QND Holding"))
        self.assertEqual(name_key_full("Qamar Nakheel Holding (QNH)"),
                         name_key_full("Qamar Nakheel Holding"))

    def test_translit(self):
        self.assertEqual(name_key_full("Mohamed Bin Fulan Trading"),
                         name_key_full("Muhammad Ibn Fulan Trading"))


class ArabicKeys(unittest.TestCase):
    def test_legal_tail_cut(self):
        self.assertEqual(arabic_trade_name("شركة نخيل القمر للتطوير العقاري شركة مساهمة مقفلة"),
                         "شركة نخيل القمر للتطوير العقاري")

    def test_duplication_folded(self):
        self.assertEqual(arabic_trade_name("شركة واحة السراب مساهمة مقفلة واحة السراب مساهمة مقفلة"),
                         "شركة واحة السراب")

    def test_ta_marbuta_and_alef(self):
        self.assertEqual(arabic_key_full("شركة أفق الرمال"), arabic_key_full("شركه افق الرمال"))

    def test_number_kept(self):
        self.assertNotEqual(arabic_key_full("واحة السراب ٨٦"), arabic_key_full("واحة السراب 87"))
        self.assertEqual(arabic_key_full("واحة السراب ٨٦"), arabic_key_full("واحة السراب 86"))


class Compare(unittest.TestCase):
    def test_same(self):
        self.assertEqual(compare("Al-Zubara Sons Co", "Alzubara Sons Company LLC"), "same")
        self.assertEqual(compare("شركة أفق الرمال للتطوير العقاري ذات مسؤولية محدودة",
                                 "شركه افق الرمال للتطوير العقاري"), "same")

    def test_core_only_is_question(self):
        self.assertEqual(compare("Qamar Nakheel Real Estate", "Qamar Nakheel Development"), "question")
        self.assertEqual(compare("شركة أفق الرمال للتطوير", "أفق الرمال للاستثمار"), "question")

    def test_different(self):
        self.assertEqual(compare("Qamar Nakheel Development", "Sahra Bayt Development"), "different")

    def test_empty_core_never_matches(self):
        self.assertEqual(compare("Saudi Real Estate Co", "Arabian Development Group"), "different")

    def test_cross_script_is_different(self):
        self.assertEqual(compare("Ofoq Al Rimal", "أفق الرمال"), "different")

    def test_bilingual_input(self):
        n = normalize("Ofoq Al Rimal Co (شركة أفق الرمال)")
        self.assertEqual(n["latin"], "Ofoq Al Rimal Co")
        self.assertTrue(n["arabic_full"])


if __name__ == "__main__":
    unittest.main()
