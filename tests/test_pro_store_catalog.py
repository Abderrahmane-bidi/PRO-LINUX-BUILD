import sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from pro_pack import build_package
from pro_repo import build_repository
from pro_store_catalog import load_store_view


class PROStoreCatalogTests(unittest.TestCase):
    def make_repo(self, root, architecture="all"):
        source = root / "source"
        source.mkdir()
        (source / "hello.txt").write_text("PRO STORE read-only test", encoding="utf-8")
        incoming = root / "incoming"
        incoming.mkdir()
        build_package(source, incoming / "demo.pro", "pro-demo", "1.0.0",
                      architecture, "Demo", "MIT")
        repo = root / "repository"
        build_repository(incoming, repo, "PRO Test", 1)
        return repo

    def test_lists_verified_repository_without_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = load_store_view(self.make_repo(Path(tmp)))
            self.assertEqual(result["store"], "PRO STORE")
            self.assertEqual(result["signature_status"], "unsigned")
            self.assertFalse(result["install_enabled"])
            self.assertFalse(result["packages"][0]["install_available"])
            self.assertEqual(result["packages"][0]["name"], "pro-demo")

    def test_filters_by_target_architecture(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = self.make_repo(Path(tmp), "amd64")
            self.assertEqual(len(load_store_view(repo, "amd64")["packages"]), 1)
            with self.assertRaisesRegex(ValueError, "architecture mismatch"):
                load_store_view(repo, "arm64")

    def test_signature_file_is_not_treated_as_trusted(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = self.make_repo(Path(tmp))
            sig = repo / "metadata" / "index.json.minisig"
            sig.write_text("not a real signature", encoding="utf-8")
            result = load_store_view(repo)
            self.assertEqual(result["signature_status"], "present_unverified")
            self.assertEqual(result["packages"][0]["signature_status"], "present_unverified")

    def test_trusted_key_requires_real_signature_verification(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = self.make_repo(root)
            sig = repo / "metadata" / "index.json.minisig"
            sig.write_text("invalid", encoding="utf-8")
            key = root / "trusted.pub"
            key.write_text("not a real key", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "signature verification failed"):
                load_store_view(repo, public_key=key)


if __name__ == "__main__":
    unittest.main()
