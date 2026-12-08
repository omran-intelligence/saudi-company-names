# The Space ships its own copy of the package (space/sync.sh). Keep it identical.
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "saudi_company_names"
COPY = ROOT / "space" / "saudi_company_names"


class SpaceCopy(unittest.TestCase):
    def test_space_copy_matches_src(self):
        src = {p.name: p.read_bytes() for p in SRC.glob("*.py")}
        copy = {p.name: p.read_bytes() for p in COPY.glob("*.py")}
        self.assertEqual(sorted(src), sorted(copy), "run space/sync.sh")
        for name in src:
            self.assertEqual(src[name], copy[name], f"{name} differs: run space/sync.sh")


if __name__ == "__main__":
    unittest.main()
