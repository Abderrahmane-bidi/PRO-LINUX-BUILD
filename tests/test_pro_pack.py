import json
import tempfile
import unittest
import zipfile
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from pro_pack import build_package



class PROPackTests(unittest.TestCase):
    def test_builds_archive_with_manifest_and_payload(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            source.mkdir()
            (source / "hello.txt").write_text("Hello PRO", encoding="utf-8")
            output = root / "out" / "demo.pro"
            result = build_package(source, output, "pro-demo", "1.0.0", "all",
                                   "Demo package", "MIT")
            self.assertTrue(output.is_file())
            self.assertEqual(result["size"], output.stat().st_size)
            with zipfile.ZipFile(output) as archive:
                self.assertEqual(archive.namelist(),
                                 ["manifest.json", "payload/hello.txt"])
                manifest = json.loads(archive.read("manifest.json"))
                self.assertEqual(manifest["name"], "pro-demo")
                self.assertEqual(archive.read("payload/hello.txt"), b"Hello PRO")

    def test_build_is_reproducible(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            source.mkdir()
            (source / "b.txt").write_text("B", encoding="utf-8")
            (source / "a.txt").write_text("A", encoding="utf-8")
            first = root / "one.pro"
            second = root / "two.pro"
            build_package(source, first, "pro-demo", "1.0.0", "all", "Demo", "MIT")
            build_package(source, second, "pro-demo", "1.0.0", "all", "Demo", "MIT")
            self.assertEqual(first.read_bytes(), second.read_bytes())

    def test_rejects_invalid_package_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            source.mkdir()
            (source / "file").write_text("x", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid package name"):
                build_package(source, root / "bad.pro", "../bad", "1", "all", "Demo", "MIT")

    def test_rejects_output_inside_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            source.mkdir()
            (source / "file").write_text("x", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "outside the source"):
                build_package(source, source / "package.pro", "pro-demo", "1", "all", "Demo", "MIT")

    def test_rejects_symlink_payload(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            source.mkdir()
            target = root / "target"
            target.write_text("outside", encoding="utf-8")
            (source / "link").symlink_to(target)
            with self.assertRaisesRegex(ValueError, "symlink"):
                build_package(source, root / "package.pro", "pro-demo", "1", "all", "Demo", "MIT")

    def test_rejects_empty_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            source.mkdir()
            with self.assertRaisesRegex(ValueError, "no regular files"):
                build_package(source, root / "package.pro", "pro-demo", "1", "all", "Demo", "MIT")


if __name__ == "__main__":
    unittest.main()
