# Checks on the HTML the demo page (space/index.html) renders through space/render.py.
import sys
import unittest
from pathlib import Path

SPACE = Path(__file__).resolve().parent.parent / "space"

class SpaceApp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(SPACE))
        import render
        cls.app = render

    def test_name_with_no_letters(self):
        for a, b in [("-", "Foo Co"), ("—", "شركة أفق الرمال"), ("Foo Co", ";"), (",", "-")]:
            verdict, headline, _ = self.app.explain(a, b)
            self.assertEqual(verdict, "different")
            self.assertIn("has no letters to compare", headline)
            html = self.app.verdict_html(a, b)
            self.assertIn("scn-empty", html)
            self.app.forms_html(a, b)

    def test_footnote_matches_fields_used(self):
        latin = [f for f, _, s in self.app.FORM_ROWS if s == "latin"][-3:]
        arabic = [f for f, _, s in self.app.FORM_ROWS if s == "arabic"][-2:]
        self.assertEqual(set(latin + arabic), self.app.MATCHED_FIELDS)


if __name__ == "__main__":
    unittest.main()
