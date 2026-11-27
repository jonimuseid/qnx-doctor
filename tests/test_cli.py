"""Tests for the CLI and the init scaffold."""

import json
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from qnx_doctor.cli import main
from qnx_doctor.init import scaffold

FIX = os.path.join(os.path.dirname(__file__), "fixtures")


class TestCLI(unittest.TestCase):
    def test_version(self):
        self.assertEqual(main(["version"]), 0)

    def test_rules_lists_all(self):
        self.assertEqual(main(["rules"]), 0)

    def test_check_good_exit_zero(self):
        self.assertEqual(main(["check", os.path.join(FIX, "good-qnx")]), 0)

    def test_check_bad_exit_two(self):
        self.assertEqual(main(["check", os.path.join(FIX, "bad-qnx")]), 2)

    def test_check_json_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "report.json")
            code = main(["check", os.path.join(FIX, "bad-qnx"),
                         "--format", "json", "--output", out])
            self.assertEqual(code, 2)
            with open(out) as handle:
                data = json.load(handle)
            self.assertEqual(data["errors"], len([f for f in data["findings"] if f["severity"] == "error"]))
            self.assertTrue(any(f["rule"] == "API001" for f in data["findings"]))

    def test_check_html_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, "report.html")
            code = main(["check", os.path.join(FIX, "good-qnx"),
                         "--format", "html", "--output", out])
            self.assertEqual(code, 0)
            with open(out) as handle:
                text = handle.read()
            self.assertIn("<!DOCTYPE html>", text)
            self.assertIn("qnx-doctor report", text)

    def test_check_missing_dir_exit_three(self):
        self.assertEqual(main(["check", "/nonexistent-dir-xyz"]), 3)

    def test_check_severity_filter(self):
        # good-qnx has no findings at all; bad-qnx with --severity error
        # still exits 2 (errors remain), but info findings are hidden.
        code = main(["check", os.path.join(FIX, "bad-qnx"), "--severity", "error"])
        self.assertEqual(code, 2)


class TestInitScaffold(unittest.TestCase):
    def test_scaffold_creates_real_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            created = scaffold(tmp, "hello-qnx")
            self.assertIn("src/hello_resmgr.c", created)
            self.assertIn("src/hello_client.c", created)
            self.assertIn("Makefile", created)
            self.assertIn("hello-qnx.bld", created)
            self.assertIn("README.md", created)
            for rel in created:
                self.assertTrue(os.path.exists(os.path.join(tmp, rel)))

    def test_scaffold_passes_own_check(self):
        # The scaffold we ship must audit clean (or at most info-level).
        from qnx_doctor.engine import check_project
        with tempfile.TemporaryDirectory() as tmp:
            scaffold(tmp, "hello-qnx")
            result = check_project(tmp)
            self.assertEqual(result.errors, [], [f.as_dict() for f in result.findings])
            self.assertEqual(result.warnings, [], [f.as_dict() for f in result.findings])
            # Inventory must include the resmgr API the server uses.
            self.assertIn("resmgr_attach", result.inventory.get("resmgr", {}))

    def test_scaffold_makefile_has_real_tabs(self):
        with tempfile.TemporaryDirectory() as tmp:
            scaffold(tmp, "hello-qnx")
            with open(os.path.join(tmp, "Makefile")) as handle:
                text = handle.read()
            self.assertIn("\t$(MAKE)", text)

    def test_scaffold_buildfile_has_balanced_braces(self):
        from qnx_doctor.buildfile import validate_buildfile
        with tempfile.TemporaryDirectory() as tmp:
            scaffold(tmp, "hello-qnx")
            findings = validate_buildfile(os.path.join(tmp, "hello-qnx.bld"),
                                          project_root=tmp)
            self.assertEqual(findings, [], [f.as_dict() for f in findings])


if __name__ == "__main__":
    unittest.main()
