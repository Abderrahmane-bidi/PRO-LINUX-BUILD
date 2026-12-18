import tempfile
import shutil
import subprocess
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from pro_repo_sign import sign_repository_index


class PRORepositorySigningTests(unittest.TestCase):
    def fixture(self, root):
        repo = root / "repo"
        metadata = repo / "metadata"
        metadata.mkdir(parents=True)
        (metadata / "index.json").write_text('{"format":1}', encoding="utf-8")
        secret = root / "offline.key"
        public = root / "trusted.pub"
        secret.write_text("private key fixture", encoding="utf-8")
        public.write_text("public key fixture", encoding="utf-8")
        return repo, secret, public

    def fake_minisign(self, root, verify_exit=0):
        executable = root / "minisign-test"
        executable.write_text(
            "#!/usr/bin/env python3\n"
            "import pathlib, sys\n"
            "args=sys.argv[1:]\n"
            "if args[0] == '-S':\n"
            " p=pathlib.Path(args[args.index('-x')+1]); p.write_text('detached test signature')\n"
            " sys.exit(0)\n"
            f"sys.exit({verify_exit})\n",
            encoding="utf-8",
        )
        executable.chmod(0o755)
        return str(executable)

    def test_creates_signature_only_after_local_verification(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo, secret, public = self.fixture(root)
            key_before = secret.read_bytes()
            executable = self.fake_minisign(root)
            result = sign_repository_index(repo, secret, public, minisign=executable)
            self.assertEqual(result, repo / "metadata" / "index.json.minisig")
            self.assertTrue(result.is_file())
            self.assertEqual(secret.read_bytes(), key_before)

    def test_does_not_publish_signature_if_verification_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo, secret, public = self.fixture(root)
            executable = self.fake_minisign(root, verify_exit=1)
            with self.assertRaisesRegex(ValueError, "did not verify"):
                sign_repository_index(repo, secret, public, minisign=executable)
            self.assertFalse((repo / "metadata" / "index.json.minisig").exists())

    def test_refuses_to_overwrite_existing_signature(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo, secret, public = self.fixture(root)
            signature = repo / "metadata" / "index.json.minisig"
            signature.write_text("existing", encoding="utf-8")
            executable = self.fake_minisign(root)
            with self.assertRaisesRegex(ValueError, "refusing to overwrite"):
                sign_repository_index(repo, secret, public, minisign=executable)
            self.assertEqual(signature.read_text(encoding="utf-8"), "existing")


    @unittest.skipUnless(shutil.which("minisign"), "minisign is not installed")
    def test_real_minisign_sign_and_verify(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo, _unused_secret, _unused_public = self.fixture(root)
            secret = root / "ephemeral-test.key"
            public = root / "ephemeral-test.pub"
            generated = subprocess.run(
                ["minisign", "-G", "-s", str(secret), "-p", str(public), "-W"],
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(generated.returncode, 0, generated.stderr)
            signature = sign_repository_index(repo, secret, public)
            self.assertTrue(signature.is_file())
            checked = subprocess.run(
                ["minisign", "-Vm", str(repo / "metadata" / "index.json"),
                 "-x", str(signature), "-p", str(public)],
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(checked.returncode, 0, checked.stderr)

    def test_rejects_symlinked_private_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo, secret, public = self.fixture(root)
            alias = root / "key-link"
            alias.symlink_to(secret)
            executable = self.fake_minisign(root)
            with self.assertRaisesRegex(ValueError, "secret key"):
                sign_repository_index(repo, alias, public, minisign=executable)


if __name__ == "__main__":
    unittest.main()
