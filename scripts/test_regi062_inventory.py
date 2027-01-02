import copy
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
from unittest.mock import patch

import regi062_inventory as mod


def digest(b):
    return hashlib.sha256(b).hexdigest()


def entry(path="one.txt", ident="AD-TEST", version="1", data=b"fixture", state="PREPARADO"):
    return {"id": ident, "version": version, "path": path, "sha256": digest(data),
            "declared_state": state}


def manifest(*items):
    return {"schema": 1, "entries": list(items)}


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "root"
        self.root.mkdir()
        (self.root / "one.txt").write_bytes(b"fixture")

    def inventory(self, *items):
        return mod.inventory(self.root, manifest(*items))

    def test_exact_hash_and_state_are_separate(self):
        report = self.inventory(entry(state="BLOQUEADO"))
        self.assertEqual(report["rows"][0]["physical_status"], "COINCIDE")
        self.assertEqual(report["rows"][0]["declared_state"], "BLOQUEADO")
        self.assertEqual(report["approval"], "NO_EVALUADA")
        self.assertFalse(report["needs_review"])

    def test_missing(self):
        report = self.inventory(entry("missing.txt"))
        self.assertEqual(report["physical_counts"], {"AUSENTE": 1})
        self.assertIsNone(report["rows"][0]["actual_sha256"])
        self.assertTrue(report["needs_review"])

    def test_missing_parent(self):
        self.assertEqual(self.inventory(entry("nonexistent/a.txt"))["physical_counts"], {"AUSENTE": 1})

    def test_changed_even_with_same_size(self):
        report = self.inventory(entry(data=b"fixturE"))
        self.assertEqual(report["physical_counts"], {"CAMBIADO": 1})
        self.assertEqual(report["rows"][0]["actual_sha256"], digest(b"fixture"))

    def test_distinct_versions_are_not_duplicate_by_identity(self):
        (self.root / "two.txt").write_bytes(b"fixture2")
        report = self.inventory(entry(), entry("two.txt", version="2", data=b"fixture2"))
        self.assertEqual(report["duplicates"], [])

    def test_duplicate_identity_and_version(self):
        (self.root / "two.txt").write_bytes(b"fixture2")
        report = self.inventory(entry(), entry("two.txt", data=b"fixture2"))
        self.assertEqual(report["duplicates"], [{"kind": "IDENTIDAD_VERSION", "rows": [1, 2]}])

    def test_duplicate_path_cached_once(self):
        report = self.inventory(entry(), entry(ident="SECOND", version="3"))
        self.assertEqual(report["bytes_read"], 7)
        self.assertEqual(report["unique_paths"], 1)
        self.assertEqual({x["kind"] for x in report["duplicates"]}, {"RUTA", "SHA_ESPERADO", "SHA_REAL"})

    def test_duplicate_physical_sha_with_distinct_paths_and_expected_sha(self):
        (self.root / "two.txt").write_bytes(b"fixture")
        report = self.inventory(entry(), entry("two.txt", ident="SECOND", data=b"other"))
        self.assertEqual(report["duplicates"], [{"kind": "SHA_REAL", "rows": [1, 2]}])
        self.assertEqual(report["physical_counts"], {"CAMBIADO": 1, "COINCIDE": 1})

    def test_duplicate_expected_sha_even_without_file(self):
        report = self.inventory(entry(), entry("missing.txt", ident="SECOND"))
        self.assertEqual(report["duplicates"], [{"kind": "SHA_ESPERADO", "rows": [1, 2]}])

    def test_deterministic_order_and_unchanged_files(self):
        (self.root / "two.txt").write_bytes(b"fixture2")
        one = entry()
        two = entry("two.txt", ident="Z", data=b"fixture2")
        a, b = self.inventory(one, two), self.inventory(two, one)
        self.assertEqual(mod.encode(a), mod.encode(b))
        self.assertEqual((self.root / "one.txt").read_bytes(), b"fixture")
        self.assertNotIn(str(self.root), mod.encode(a))

    def test_nested_safe_path(self):
        (self.root / "folder").mkdir()
        (self.root / "folder" / "two.txt").write_bytes(b"fixture")
        self.assertEqual(self.inventory(entry("folder/two.txt"))["physical_counts"], {"COINCIDE": 1})

    def test_invalid_paths(self):
        for path in ("../one.txt", "a/../one.txt", "/etc/passwd", "C:/file",
                     "a\\one.txt", "a//one.txt", "./one.txt", "one.txt/",
                     "a\x00.txt", "a/%2e%2e/b", "one.txt.", "a/./b", "a/"*13+"b"):
            with self.subTest(path=path):
                with self.assertRaises(mod.InventoryError):
                    self.inventory(entry(path))

    def test_symlink_file_not_read(self):
        target = Path(self.temp.name) / "outside.txt"
        target.write_bytes(b"outside")
        (self.root / "link.txt").symlink_to(target)
        report = self.inventory(entry("link.txt", data=b"outside"))
        self.assertEqual(report["physical_counts"], {"RUTA_NO_SEGURA": 1})
        self.assertEqual(report["bytes_read"], 0)

    def test_hardlink_rejected(self):
        target = Path(self.temp.name) / "outside.txt"
        target.write_bytes(b"outside")
        os.link(target, self.root / "hard.txt")
        report = self.inventory(entry("hard.txt", data=b"outside"))
        self.assertEqual(report["physical_counts"], {"RUTA_NO_SEGURA": 1})
        self.assertEqual(report["bytes_read"], 0)

    def test_replacement_during_read(self):
        original_read = os.read
        def read_and_replace(fd, n):
            value = original_read(fd, n)
            (self.root / "one.txt").rename(self.root / "old.txt")
            (self.root / "one.txt").write_bytes(b"fixture")
            return value
        with patch.object(mod.os, "read", side_effect=read_and_replace):
            report = self.inventory(entry())
        self.assertEqual(report["physical_counts"], {"CAMBIO_DURANTE_LECTURA": 1})

    def test_symlink_directory_not_read(self):
        target = Path(self.temp.name) / "outside"
        target.mkdir()
        (target / "secret.txt").write_bytes(b"fake")
        (self.root / "link").symlink_to(target, target_is_directory=True)
        self.assertEqual(self.inventory(entry("link/secret.txt"))["physical_counts"], {"RUTA_NO_SEGURA": 1})

    def test_symlink_root_rejected(self):
        link = Path(self.temp.name) / "rootlink"
        link.symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(mod.InventoryError):
            mod.inventory(link, manifest(entry()))

    def test_nonregular_directory(self):
        (self.root / "dir").mkdir()
        self.assertEqual(self.inventory(entry("dir"))["physical_counts"], {"NO_REGULAR": 1})

    def test_fifo_nonblocking(self):
        os.mkfifo(self.root / "fifo")
        self.assertEqual(self.inventory(entry("fifo"))["physical_counts"], {"NO_REGULAR": 1})

    def test_file_budget(self):
        with patch.object(mod, "MAX_FILE", 6):
            report = self.inventory(entry())
        self.assertEqual(report["physical_counts"], {"LIMITE_ARCHIVO": 1})
        self.assertEqual(report["bytes_read"], 0)

    def test_global_budget(self):
        (self.root / "two.txt").write_bytes(b"fixture2")
        with patch.object(mod, "MAX_TOTAL", 10):
            report = self.inventory(entry(), entry("two.txt", ident="Z", data=b"fixture2"))
        self.assertEqual(report["physical_counts"], {"COINCIDE": 1, "LIMITE_TOTAL": 1})
        self.assertEqual(report["bytes_read"], 7)

    def test_mutation_detected_after_read(self):
        original_read = os.read
        def read_and_change(fd, n):
            value = original_read(fd, n)
            (self.root / "one.txt").write_bytes(b"changing")
            return value
        with patch.object(mod.os, "read", side_effect=read_and_change):
            report = self.inventory(entry())
        self.assertEqual(report["physical_counts"], {"CAMBIO_DURANTE_LECTURA": 1})

    def test_invalid_schema_and_entries(self):
        for bad in (None, {}, {"schema": True, "entries": [entry()]},
                    {"schema": 1, "entries": []}, {"schema": 1, "entries": [entry()] * 201},
                    {"schema": 2, "entries": [entry()]}):
            with self.subTest(bad=str(bad)[:40]):
                with self.assertRaises(mod.InventoryError):
                    mod.inventory(self.root, bad)

    def test_invalid_row_fields(self):
        for key, value in (("id", "../id"), ("version", ""), ("sha256", "unknown"),
                           ("sha256", digest(b"x").upper()), ("declared_state", "APROBADO"),
                           ("declared_state", []), ("path", 1), ("extra", "x")):
            item = entry()
            item[key] = value
            with self.subTest(key=key):
                with self.assertRaises(mod.InventoryError):
                    self.inventory(item)

    def test_duplicate_json_keys(self):
        f = Path(self.temp.name) / "manifest.json"
        f.write_text('{"schema":1,"schema":1,"entries":[]}')
        with self.assertRaises(mod.InventoryError):
            mod.load_manifest(f)

    def test_manifest_size_and_symlink(self):
        f = Path(self.temp.name) / "manifest.json"
        f.write_text("x" * 100)
        link = Path(self.temp.name) / "m-link"
        link.symlink_to(f)
        with patch.object(mod, "MAX_MANIFEST", 99):
            with self.assertRaises(mod.InventoryError):
                mod.load_manifest(f)
        with self.assertRaises(mod.InventoryError):
            mod.load_manifest(link)

    def test_invalid_json_and_utf8(self):
        f = Path(self.temp.name) / "manifest.json"
        for raw in (b"{broken", b"\xff", b"["*2000):
            f.write_bytes(raw)
            with self.assertRaises(mod.InventoryError):
                mod.load_manifest(f)

    def test_cli_exit_codes_and_no_report_on_invalid(self):
        f = Path(self.temp.name) / "manifest.json"
        for m, code in ((manifest(entry()), 0), (manifest(entry("missing")), 1), ({}, 2)):
            f.write_text(json.dumps(m))
            out, err = StringIO(), StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                observed = mod.main(["--root", str(self.root), "--manifest", str(f)])
            self.assertEqual(observed, code)
            if code == 2:
                self.assertEqual(out.getvalue(), "")
                self.assertNotIn(str(self.root), err.getvalue())
            else:
                self.assertEqual(json.loads(out.getvalue())["approval"], "NO_EVALUADA")

    def test_same_path_different_hashes(self):
        report = self.inventory(entry(), entry(ident="SECOND", data=b"bad"))
        self.assertEqual(report["physical_counts"], {"CAMBIADO": 1, "COINCIDE": 1})
        self.assertEqual(report["bytes_read"], 7)

    def test_zero_byte_file(self):
        (self.root / "empty").touch()
        self.assertEqual(self.inventory(entry("empty", data=b""))["physical_counts"], {"COINCIDE": 1})

    def test_no_extras_scan_or_approval(self):
        (self.root / "unlisted.txt").write_bytes(b"not registered")
        report = self.inventory(entry())
        self.assertEqual(len(report["rows"]), 1)
        self.assertEqual(report["scope"], "MANIFIESTO_EXPLICITO_SOLO_LECTURA")


class DemoTests(unittest.TestCase):
    def test_demo_index_reproducible(self):
        from regi062_demo import generate
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            with redirect_stdout(StringIO()):
                a = generate(root / "a")
                b = generate(root / "b")
                with self.assertRaises(FileExistsError):
                    generate(root / "a")
            self.assertEqual(a, b)
            self.assertEqual((root / "a/index.json").read_bytes(),
                             (root / "b/index.json").read_bytes())
            self.assertEqual(a["physical_counts"], {"AUSENTE": 1, "CAMBIADO": 2, "COINCIDE": 3})
            self.assertEqual({x["kind"] for x in a["duplicates"]},
                             {"RUTA", "SHA_ESPERADO", "SHA_REAL"})


if __name__ == "__main__":
    unittest.main()
