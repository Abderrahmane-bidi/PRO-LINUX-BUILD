import json, tempfile, unittest, sys, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from pro_pack import build_package
from pro_repo import build_repository

class PRORepositoryTests(unittest.TestCase):
    def test_stages_verified_package_and_index(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); src=root/"src"; src.mkdir()
            (src/"app.txt").write_text("PRO demo", encoding="utf-8")
            pkgdir=root/"incoming"; pkgdir.mkdir()
            build_package(src,pkgdir/"demo.pro","pro-demo","1.0.0","all","Demo","MIT")
            out=root/"repo"
            index=build_repository(pkgdir,out,"PRO Test",7)
            self.assertEqual(index["sequence"],7)
            self.assertEqual(len(index["packages"]),1)
            record=index["packages"][0]
            self.assertTrue((out/record["filename"]).is_file())
            self.assertEqual(json.loads((out/"metadata/index.json").read_text())["packages"],index["packages"])

    def test_rejects_existing_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); src=root/"src"; src.mkdir()
            (src/"app.txt").write_text("x",encoding="utf-8")
            pkg=root/"p"; pkg.mkdir()
            build_package(src,pkg/"p.pro","pro-p","1","all","P","MIT")
            out=root/"repo"; out.mkdir()
            with self.assertRaisesRegex(ValueError,"already exists"):
                build_repository(pkg,out,"PRO",1)

    def test_rejects_duplicate_package_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); pkg=root/"pkgs"; pkg.mkdir()
            for version, filename in [("1.0","one.pro"),("2.0","two.pro")]:
                src=root/filename; src.mkdir()
                (src/"x").write_text(version,encoding="utf-8")
                build_package(src,pkg/filename,"pro-same",version,"all","Demo","MIT")
            with self.assertRaisesRegex(ValueError,"duplicate package"):
                build_repository(pkg,root/"repo","PRO",1)

    def test_rejects_unsafe_version_path_component(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); pkg=root/"pkgs"; pkg.mkdir()
            src=root/"src"; src.mkdir()
            (src/"x").write_text("x",encoding="utf-8")
            archive=pkg/"bad.pro"
            build_package(src,archive,"pro-bad","1.0","all","Demo","MIT")
            rewritten=pkg/"rewritten.pro"
            with zipfile.ZipFile(archive) as original, zipfile.ZipFile(rewritten,"w") as changed:
                for item in original.infolist():
                    data=original.read(item.filename)
                    if item.filename=="manifest.json":
                        manifest=json.loads(data)
                        manifest["version"]="../escape"
                        data=json.dumps(manifest,separators=(",",":")).encode()
                    changed.writestr(item,data)
            rewritten.replace(archive)
            with self.assertRaisesRegex(ValueError,"unsafe package version"):
                build_repository(pkg,root/"repo","PRO",1)

if __name__=="__main__": unittest.main()
