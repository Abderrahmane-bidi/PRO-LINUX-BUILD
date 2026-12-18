import json, tempfile, unittest, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from pro_pack import build_package
from pro_repo import build_repository
from pro_repo_verify import verify_repository

class PRORepositoryVerifyTests(unittest.TestCase):
    def make_repo(self, root, architecture="all"):
        source=root/"source"; source.mkdir()
        (source/"app.txt").write_text("PRO repository",encoding="utf-8")
        incoming=root/"incoming"; incoming.mkdir()
        build_package(source,incoming/"demo.pro","pro-demo","1.0.0",architecture,"Demo","MIT")
        out=root/"repository"
        build_repository(incoming,out,"PRO Test",1)
        return out

    def test_accepts_valid_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            result=verify_repository(self.make_repo(Path(tmp)))
            self.assertTrue(result["valid"])
            self.assertEqual(result["packages"],1)
            self.assertFalse(result["signed"])


    def test_accepts_universal_package_for_both_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = self.make_repo(Path(tmp), "all")
            self.assertEqual(verify_repository(repo, "amd64")["target_architecture"], "amd64")
            self.assertEqual(verify_repository(repo, "arm64")["target_architecture"], "arm64")

    def test_rejects_package_for_wrong_target_architecture(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = self.make_repo(Path(tmp), "amd64")
            with self.assertRaisesRegex(ValueError, "architecture mismatch"):
                verify_repository(repo, "arm64")

    def test_rejects_invalid_target_architecture(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = self.make_repo(Path(tmp))
            with self.assertRaisesRegex(ValueError, "target architecture"):
                verify_repository(repo, "x86")

    def test_rejects_tampered_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); repo=self.make_repo(root)
            package=next((repo/"packages").rglob("*.pro"))
            package.write_bytes(package.read_bytes()+b"tamper")
            with self.assertRaisesRegex(ValueError,"size mismatch|SHA-256 mismatch"):
                verify_repository(repo)

    def test_rejects_unsafe_index_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); repo=self.make_repo(root)
            path=repo/"metadata/index.json"
            index=json.loads(path.read_text())
            index["packages"][0]["filename"]="packages/pro-demo/1.0.0/../../escape.pro"
            path.write_text(json.dumps(index))
            with self.assertRaisesRegex(ValueError,"unsafe filename"):
                verify_repository(repo)

    def test_rejects_archive_identity_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); repo=self.make_repo(root)
            path=repo/"metadata/index.json"
            index=json.loads(path.read_text())
            index["packages"][0]["version"]="2.0.0"
            path.write_text(json.dumps(index))
            with self.assertRaisesRegex(ValueError,"package path does not match identity"):
                verify_repository(repo)


    def test_rejects_symlinked_package_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); repo=self.make_repo(root)
            package=next((repo/"packages").rglob("*.pro"))
            version_dir=package.parent
            outside=root/"external-version"
            outside.mkdir()
            (outside/package.name).write_bytes(package.read_bytes())
            package.unlink()
            version_dir.rmdir()
            version_dir.symlink_to(outside, target_is_directory=True)
            with self.assertRaisesRegex(ValueError,"symlink path component"):
                verify_repository(repo)

    def test_rejects_symlinked_metadata_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); repo=self.make_repo(root)
            metadata=repo/"metadata"
            outside=root/"external-metadata"
            outside.mkdir()
            (outside/"index.json").write_bytes((metadata/"index.json").read_bytes())
            metadata.rename(root/"metadata-original")
            metadata.symlink_to(outside, target_is_directory=True)
            with self.assertRaisesRegex(ValueError,"metadata directory"):
                verify_repository(repo)

if __name__=="__main__": unittest.main()
