import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PPM = ROOT / "tools" / "ppm.py"


class PPMTests(unittest.TestCase):
    def run_ppm(self, catalog, *args):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "catalog.json"
            path.write_text(json.dumps(catalog), encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(PPM), "--catalog", str(path), *args],
                text=True, capture_output=True, check=False,
            )

    def test_list_shows_catalog_package(self):
        result = self.run_ppm({
            "format": 1,
            "packages": [{
                "name": "pro-demo", "version": "1.0.0",
                "architecture": "all"
            }]
        }, "list")
        self.assertEqual(result.returncode, 0)
        self.assertIn("pro-demo", result.stdout)

    def test_info_returns_package_metadata(self):
        result = self.run_ppm({
            "format": 1,
            "packages": [{
                "name": "pro-demo", "version": "1.0.0",
                "architecture": "all"
            }]
        }, "info", "pro-demo")
        self.assertEqual(result.returncode, 0)
        self.assertIn('"version": "1.0.0"', result.stdout)

    def test_missing_package_returns_one(self):
        result = self.run_ppm({"format": 1, "packages": []}, "info", "missing")
        self.assertEqual(result.returncode, 1)

    def test_verify_rejects_invalid_architecture(self):
        result = self.run_ppm({
            "format": 1,
            "packages": [{
                "name": "pro-demo", "version": "1.0.0",
                "architecture": "unknown"
            }]
        }, "verify")
        self.assertEqual(result.returncode, 2)
        self.assertIn("unsupported architecture", result.stderr)

    def test_verify_rejects_duplicate_names(self):
        item = {"name": "pro-demo", "version": "1.0.0", "architecture": "all"}
        result = self.run_ppm({"format": 1, "packages": [item, item]}, "verify")
        self.assertEqual(result.returncode, 2)
        self.assertIn("duplicate package", result.stderr)


if __name__ == "__main__":
    unittest.main()
