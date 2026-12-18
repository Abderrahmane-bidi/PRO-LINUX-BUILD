import ast
import unittest
from pathlib import Path


class ProStoreGuiSafetyTests(unittest.TestCase):
    def test_gui_is_valid_python_and_has_no_package_mutation_controls(self):
        source = (Path(__file__).parents[1] / "apps/pro-store/pro-store.py").read_text(encoding="utf-8")
        ast.parse(source)
        lowered = source.lower()
        for forbidden in ("apt install", "apt remove", "subprocess", "os.system", "exec("):
            self.assertNotIn(forbidden, lowered)
        self.assertIn("load_store_view", source)
        self.assertIn("READ ONLY", source)
        self.assertIn("integrity verified", source)


if __name__ == "__main__":
    unittest.main()
