import hashlib
import json
import os
import shutil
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

    def test_repository_sample_catalog_validates(self):
        result = subprocess.run(
            [sys.executable, str(PPM), "--catalog",
             str(ROOT / "pro-packages" / "catalog.json"), "verify"],
            text=True, capture_output=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("2 package(s)", result.stdout)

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

    def test_verify_rejects_parent_path(self):
        item = {
            "name": "pro-demo", "version": "1.0.0", "architecture": "all",
            "filename": "../outside.pkg", "size": 10, "sha256": "a" * 64
        }
        result = self.run_ppm({"format": 1, "packages": [item]}, "verify")
        self.assertEqual(result.returncode, 2)
        self.assertIn("safe relative POSIX path", result.stderr)

    def test_verify_rejects_absolute_path(self):
        item = {
            "name": "pro-demo", "version": "1.0.0", "architecture": "all",
            "filename": "/tmp/outside.pkg", "size": 10, "sha256": "a" * 64
        }
        result = self.run_ppm({"format": 1, "packages": [item]}, "verify")
        self.assertEqual(result.returncode, 2)
        self.assertIn("safe relative POSIX path", result.stderr)

    def test_verify_rejects_invalid_size(self):
        item = {
            "name": "pro-demo", "version": "1.0.0", "architecture": "all",
            "filename": "pool/pro-demo.pkg", "size": True, "sha256": "a" * 64
        }
        result = self.run_ppm({"format": 1, "packages": [item]}, "verify")
        self.assertEqual(result.returncode, 2)
        self.assertIn("positive integer", result.stderr)

    def test_verify_rejects_malformed_sha256(self):
        item = {
            "name": "pro-demo", "version": "1.0.0", "architecture": "all",
            "filename": "pool/pro-demo.pkg", "size": 10, "sha256": "xyz"
        }
        result = self.run_ppm({"format": 1, "packages": [item]}, "verify")
        self.assertEqual(result.returncode, 2)
        self.assertIn("64 lowercase hex", result.stderr)

    def test_verify_rejects_invalid_dependencies(self):
        item = {
            "name": "pro-demo", "version": "1.0.0", "architecture": "all",
            "depends": "not-a-list"
        }
        result = self.run_ppm({"format": 1, "packages": [item]}, "verify")
        self.assertEqual(result.returncode, 2)
        self.assertIn("depends must be a list", result.stderr)

    def test_verify_file_accepts_matching_hash(self):
        payload = b"PRO package test payload"
        digest = hashlib.sha256(payload).hexdigest()
        with tempfile.TemporaryDirectory() as tmp:
            catalog_path = Path(tmp) / "catalog.json"
            payload_path = Path(tmp) / "demo.pkg"
            payload_path.write_bytes(payload)
            catalog_path.write_text(json.dumps({
                "format": 1,
                "packages": [{
                    "name": "pro-demo", "version": "1.0.0",
                    "architecture": "all", "sha256": digest
                }]
            }), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(PPM), "--catalog", str(catalog_path),
                 "verify-file", "pro-demo", str(payload_path)],
                text=True, capture_output=True, check=False,
            )
        self.assertEqual(result.returncode, 0)
        self.assertIn("SHA-256 OK", result.stdout)

    def test_verify_file_rejects_wrong_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            catalog_path = Path(tmp) / "catalog.json"
            payload_path = Path(tmp) / "demo.pkg"
            payload_path.write_bytes(b"not the expected payload")
            catalog_path.write_text(json.dumps({
                "format": 1,
                "packages": [{
                    "name": "pro-demo", "version": "1.0.0",
                    "architecture": "all", "sha256": "0" * 64
                }]
            }), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(PPM), "--catalog", str(catalog_path),
                 "verify-file", "pro-demo", str(payload_path)],
                text=True, capture_output=True, check=False,
            )
        self.assertEqual(result.returncode, 2)
        self.assertIn("mismatch", result.stderr)

    def run_signature_check(self, fake_exit):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            index = root / "index.json"
            signature = root / "index.json.minisig"
            public_key = root / "trusted.pub"
            index.write_text('{"format":1,"packages":[]}', encoding="utf-8")
            signature.write_text("test signature", encoding="utf-8")
            public_key.write_text("trusted test key", encoding="utf-8")
            fake_bin = root / "bin"
            fake_bin.mkdir()
            fake_minisign = fake_bin / "minisign"
            fake_minisign.write_text(
                "#!/bin/sh\necho 'fake minisign result'\nexit " + str(fake_exit) + "\n",
                encoding="utf-8",
            )
            fake_minisign.chmod(0o755)
            env = os.environ.copy()
            env["PATH"] = str(fake_bin) + os.pathsep + env.get("PATH", "")
            return subprocess.run(
                [sys.executable, str(PPM), "verify-signature",
                 str(index), str(signature), "--public-key", str(public_key)],
                text=True, capture_output=True, check=False, env=env,
            )

    def test_signature_command_accepts_successful_minisign_result(self):
        result = self.run_signature_check(0)
        self.assertEqual(result.returncode, 0)
        self.assertIn("fake minisign result", result.stdout)

    def test_signature_command_rejects_failed_minisign_result(self):
        result = self.run_signature_check(1)
        self.assertEqual(result.returncode, 2)
        self.assertIn("fake minisign result", result.stderr)


    def test_verify_package_checks_archive_and_catalog(self):
        sys.path.insert(0, str(ROOT / "tools"))
        from pro_pack import build_package
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            source.mkdir()
            (source / "hello.txt").write_text("hello", encoding="utf-8")
            package_path = root / "demo.pro"
            built = build_package(source, package_path, "pro-demo", "1.0.0",
                                  "all", "Demo", "MIT")
            catalog_path = root / "catalog.json"
            catalog_path.write_text(json.dumps({
                "format": 1,
                "packages": [{
                    "name": "pro-demo", "version": "1.0.0",
                    "architecture": "all", "size": built["size"],
                    "sha256": built["sha256"]
                }]
            }), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(PPM), "--catalog", str(catalog_path),
                 "verify-package", "pro-demo", str(package_path)],
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("archive valid", result.stdout)

    def test_verify_package_rejects_catalog_hash_mismatch(self):
        sys.path.insert(0, str(ROOT / "tools"))
        from pro_pack import build_package
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            source.mkdir()
            (source / "hello.txt").write_text("hello", encoding="utf-8")
            package_path = root / "demo.pro"
            build_package(source, package_path, "pro-demo", "1.0.0",
                          "all", "Demo", "MIT")
            catalog_path = root / "catalog.json"
            catalog_path.write_text(json.dumps({
                "format": 1,
                "packages": [{
                    "name": "pro-demo", "version": "1.0.0",
                    "architecture": "all", "sha256": "0" * 64
                }]
            }), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(PPM), "--catalog", str(catalog_path),
                 "verify-package", "pro-demo", str(package_path)],
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("SHA-256 does not match", result.stderr)



    def test_verify_repository_command_accepts_valid_repository(self):
        sys.path.insert(0, str(ROOT / "tools"))
        from pro_pack import build_package
        from pro_repo import build_repository
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            source.mkdir()
            (source / "app.txt").write_text("PRO repo", encoding="utf-8")
            incoming = root / "incoming"
            incoming.mkdir()
            build_package(source, incoming / "demo.pro", "pro-demo", "1.0.0",
                          "all", "Demo", "MIT")
            repository = root / "repository"
            build_repository(incoming, repository, "PRO Test", 1)
            result = subprocess.run(
                [sys.executable, str(PPM), "verify-repository", str(repository)],
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('"valid": true', result.stdout)
            self.assertIn('"signed": false', result.stdout)

    def test_verify_repository_command_rejects_invalid_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(
                [sys.executable, str(PPM), "verify-repository", tmp],
                text=True, capture_output=True, check=False,
            )
        self.assertEqual(result.returncode, 2)
        self.assertIn("repository verification failed", result.stderr)


    def run_signed_repository_check(self, fake_exit, sequence=1, initial_state=None, use_state=False):
        sys.path.insert(0, str(ROOT / "tools"))
        from pro_pack import build_package
        from pro_repo import build_repository
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            source.mkdir()
            (source / "app.txt").write_text("signed test", encoding="utf-8")
            incoming = root / "incoming"
            incoming.mkdir()
            build_package(source, incoming / "demo.pro", "pro-demo", "1.0.0",
                          "all", "Demo", "MIT")
            repository = root / "repository"
            build_repository(incoming, repository, "PRO Signed Test", sequence)
            metadata = repository / "metadata"
            signature = metadata / "index.json.minisig"
            public_key = root / "trusted.pub"
            signature.write_text("test signature", encoding="utf-8")
            public_key.write_text("trusted public key", encoding="utf-8")
            fake_bin = root / "bin"
            fake_bin.mkdir()
            fake_minisign = fake_bin / "minisign"
            fake_minisign.write_text(
                "#!/bin/sh\necho 'fake minisign verification'\nexit "
                + str(fake_exit) + "\n", encoding="utf-8"
            )
            fake_minisign.chmod(0o755)
            env = os.environ.copy()
            env["PATH"] = str(fake_bin) + os.pathsep + env.get("PATH", "")
            command = [sys.executable, str(PPM), "verify-signed-repository",
                       str(repository), "--public-key", str(public_key)]
            if use_state:
                state_file = root / "trusted-state.json"
                if initial_state is not None:
                    state_file.write_text(json.dumps(initial_state), encoding="utf-8")
                command.extend(["--state-file", str(state_file)])
            return subprocess.run(
                command, text=True, capture_output=True, check=False, env=env,
            )

    def test_signed_repository_requires_successful_signature(self):
        result = self.run_signed_repository_check(0)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('"signed": true', result.stdout)
        self.assertIn('"valid": true', result.stdout)

    def test_signed_repository_rejects_invalid_signature(self):
        result = self.run_signed_repository_check(1)
        self.assertEqual(result.returncode, 2)
        self.assertIn("signature verification failed", result.stderr)



    def test_signed_repository_rejects_replayed_sequence(self):
        result = self.run_signed_repository_check(
            0, sequence=7,
            initial_state={"format": 1, "repository": "PRO Signed Test", "sequence": 7},
            use_state=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("rollback or replay rejected", result.stderr)

    def test_signed_repository_advances_trusted_sequence(self):
        result = self.run_signed_repository_check(
            0, sequence=8,
            initial_state={"format": 1, "repository": "PRO Signed Test", "sequence": 7},
            use_state=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('"rollback_protection": true', result.stdout)
        self.assertIn("trusted sequence advanced", result.stdout)

    def test_signed_repository_rejects_state_for_another_repository(self):
        result = self.run_signed_repository_check(
            0, sequence=8,
            initial_state={"format": 1, "repository": "OTHER", "sequence": 7},
            use_state=True,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("different repository", result.stderr)

    @unittest.skipUnless(shutil.which("minisign"), "minisign is not installed")
    def test_real_minisign_signature_verification(self):
        sys.path.insert(0, str(ROOT / "tools"))
        from pro_pack import build_package
        from pro_repo import build_repository
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            source.mkdir()
            (source / "app.txt").write_text("real crypto test", encoding="utf-8")
            incoming = root / "incoming"
            incoming.mkdir()
            build_package(source, incoming / "demo.pro", "pro-demo", "1.0.0",
                          "all", "Demo", "MIT")
            repository = root / "repository"
            build_repository(incoming, repository, "PRO Minisign Test", 1)
            secret = root / "test.key"
            public = root / "test.pub"
            signature = repository / "metadata" / "index.json.minisig"
            generated = subprocess.run(
                ["minisign", "-G", "-s", str(secret), "-p", str(public), "-W"],
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(generated.returncode, 0, generated.stderr)
            signed = subprocess.run(
                ["minisign", "-S", "-s", str(secret), "-m",
                 str(repository / "metadata" / "index.json"), "-x", str(signature)],
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(signed.returncode, 0, signed.stderr)
            result = subprocess.run(
                [sys.executable, str(PPM), "verify-signed-repository",
                 str(repository), "--public-key", str(public)],
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('"signed": true', result.stdout)

if __name__ == "__main__":
    unittest.main()
