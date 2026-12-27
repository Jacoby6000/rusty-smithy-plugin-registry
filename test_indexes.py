import json
import os
import unittest
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from contracts import parse
from indexes import files, generate, load_packages, update

EXAMPLE = Path(__file__).parent / "examples/package.json"


def rename(package, repo):
    package["repository"] = repo
    for release in package["releases"]:
        for item in [release["metadata"], *release["assets"]]:
            item["url"] = f"https://api.github.com/repos/{repo}/releases/assets/{item['assetId']}"
    return package


class IndexTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.source = self.root / "registry"
        self.source.mkdir()
        self.db = self.root / "plugin_db"
        self.package = json.loads(EXAMPLE.read_bytes())
        self.original = self.package["releases"][0]

    def write(self, package):
        path = self.source / (package["repository"].lower() + ".json")
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(package), encoding="utf-8")
        return path

    def snapshot(self):
        return {p.relative_to(self.db): p.read_bytes() for p in files(self.db)}

    def test_empty_catalog_and_missing_input(self):
        update(self.root, check=False)
        self.assertEqual((self.db / "plugin_list_index.txt").read_bytes(), b"")
        self.assertEqual(
            parse("search", (self.db / "search-index.json").read_bytes())["releases"], []
        )
        self.source.rmdir()
        with self.assertRaisesRegex(ValueError, "directory"):
            update(self.root, check=False)

    def test_rename_and_withdrawal_round_trip(self):
        path = self.write(self.package)
        update(self.root, check=False)
        first = self.db / "packages/example/tools.json"
        self.assertEqual(parse("package", first.read_bytes())["repositoryId"], 100)
        path.unlink()
        self.original.update(status="withdrawn", advisory="Publisher withdrew this build")
        self.write(rename(self.package, "New-Org/Tools"))
        update(self.root, check=False)
        self.assertFalse(first.exists())
        self.assertEqual((self.db / "plugin_list_index.txt").read_bytes(), b"new-org/tools\n")
        record = parse("package", (self.db / "packages/new-org/tools.json").read_bytes())
        self.assertEqual(record["repositoryId"], 100)
        self.assertEqual(record["releases"][0]["advisory"], self.original["advisory"])
        search = parse("search", (self.db / "search-index.json").read_bytes())
        row = search["releases"][0]
        self.assertEqual(row["status"], "withdrawn")
        self.assertEqual(row["repository"], "New-Org/Tools")
        self.assertNotIn("assets", row)
        self.assertEqual(row["plugins"]["check-service"], ["x86_64-unknown-linux-gnu"])

    def test_deterministic_order_and_no_rewrite(self):
        second = deepcopy(self.original)
        second.update(tag="v2", releaseId=201, publishedAt="2026-02-01T00:00:00Z")
        second["manifest"]["version"] = "2.0.0"
        for item in [second["metadata"], *second["assets"]]:
            item["assetId"] += 10
        self.package["releases"].append(second)
        self.write(rename(self.package, "example/tools"))
        other = rename(json.loads(EXAMPLE.read_bytes()), "A/Other")
        other["repositoryId"] = 101
        self.write(other)
        update(self.root, check=False)
        snapshot = self.snapshot()
        rows = parse("search", snapshot[Path("search-index.json")])["releases"]
        self.assertEqual(
            [(r["repository"], r["tag"]) for r in rows],
            [
                ("A/Other", "tools-v1.2.3"),
                ("example/tools", "v2"),
                ("example/tools", "tools-v1.2.3"),
            ],
        )
        self.package["releases"].reverse()
        self.original["assets"].reverse()
        self.write(dict(reversed(list(self.package.items()))))
        packages = load_packages(self.source)
        self.assertEqual(generate(packages), generate(dict(reversed(list(packages.items())))))
        update(self.root, check=True)
        with patch("indexes.os.rename", side_effect=AssertionError("rewrote identical DB")):
            update(self.root, check=False)
        self.assertEqual(snapshot, self.snapshot())

    def test_check_detects_missing_extra_and_modified_without_repair(self):
        self.write(self.package)
        update(self.root, check=False)
        (self.db / "search-index.json").unlink()
        (self.db / "untracked").write_bytes(b"extra")
        (self.db / "plugin_list_index.txt").write_bytes(b"wrong")
        before = self.snapshot()
        with self.assertRaisesRegex(
            ValueError, "plugin_list_index.txt, search-index.json, untracked"
        ):
            update(self.root, check=True)
        self.assertEqual(before, self.snapshot())

    def test_duplicate_id_and_noncanonical_paths_fail_before_writes(self):
        self.write(self.package)
        update(self.root, check=False)
        before = self.snapshot()
        path = self.write(rename(self.package, "a/another"))
        with self.assertRaisesRegex(ValueError, "duplicate repository"):
            update(self.root, check=False)
        path.rename(path.with_name("Another.json"))
        with self.assertRaisesRegex(ValueError, "expected a/another"):
            update(self.root, check=True)
        self.assertEqual(before, self.snapshot())

    def test_symlinks_cannot_escape_source_or_output(self):
        update(self.root, check=False)
        for directory in (self.source, self.db):
            with self.subTest(directory=directory):
                link = directory / "escape"
                link.symlink_to(self.root, target_is_directory=True)
                with self.assertRaisesRegex(ValueError, "symlink"):
                    update(self.root, check=False)
                link.unlink()

    def test_failed_replacement_restores_previous_database(self):
        update(self.root, check=False)
        self.write(self.package)
        before = self.snapshot()
        rename_path = os.rename

        def interrupt(source, destination):
            if source.name == "new":
                raise OSError("interrupted")
            rename_path(source, destination)

        with (
            patch("indexes.os.rename", side_effect=interrupt),
            self.assertRaisesRegex(OSError, "interrupted"),
        ):
            update(self.root, check=False)
        self.assertEqual(before, self.snapshot())
