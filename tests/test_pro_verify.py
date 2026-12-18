import tempfile, unittest, zipfile, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from pro_pack import build_package
from pro_verify import verify_package

class PROVerifyTests(unittest.TestCase):
    def build(self, root):
        src = root / "src"; src.mkdir()
        (src / "hello.txt").write_text("hello PRO", encoding="utf-8")
        out = root / "demo.pro"
        build_package(src, out, "pro-demo", "1.0.0", "all", "Demo", "MIT")
        return out

    def test_valid_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = verify_package(str(self.build(Path(tmp))))
            self.assertTrue(result["valid"])
            self.assertEqual(result["verified_files"], 1)

    def test_rejects_tampered_payload(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); src = self.build(root); out = root / "bad.pro"
            with zipfile.ZipFile(src) as a, zipfile.ZipFile(out, "w") as b:
                for item in a.infolist():
                    b.writestr(item, b"tampered" if item.filename == "payload/hello.txt" else a.read(item.filename))
            with self.assertRaisesRegex(ValueError, "size mismatch|SHA-256 mismatch"):
                verify_package(str(out))

    def test_rejects_extra_member(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); src = self.build(root); out = root / "extra.pro"
            with zipfile.ZipFile(src) as a, zipfile.ZipFile(out, "w") as b:
                for item in a.infolist(): b.writestr(item, a.read(item.filename))
                b.writestr("payload/extra.txt", b"extra")
            with self.assertRaisesRegex(ValueError, "archive/manifest mismatch"):
                verify_package(str(out))

    def test_rejects_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "bad.pro"
            with zipfile.ZipFile(out, "w") as a: a.writestr("../escape", b"bad")
            with self.assertRaisesRegex(ValueError, "unsafe archive path"):
                verify_package(str(out))

if __name__ == "__main__": unittest.main()
