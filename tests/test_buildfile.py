"""Tests for the mkifs buildfile validator."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from qnx_doctor.buildfile import validate_buildfile

FIX = os.path.join(os.path.dirname(__file__), "fixtures")


def rules(findings):
    return {f.rule for f in findings}


class TestGoodBuildfile(unittest.TestCase):
    def test_good_bld_is_clean(self):
        path = os.path.join(FIX, "good-qnx", "good.bld")
        findings = validate_buildfile(path, project_root=os.path.join(FIX, "good-qnx"))
        self.assertEqual(findings, [], [f.as_dict() for f in findings])


class TestBadBuildfile(unittest.TestCase):
    def setUp(self):
        path = os.path.join(FIX, "bad-qnx", "broken.bld")
        self.findings = validate_buildfile(
            path, project_root=os.path.join(FIX, "bad-qnx"))
        self.by_rule = {}
        for f in self.findings:
            self.by_rule.setdefault(f.rule, []).append(f)

    def test_missing_bootstrap(self):
        self.assertIn("BLD002", self.by_rule)

    def test_unbalanced_brace(self):
        self.assertIn("BLD001", self.by_rule)

    def test_backslash_continuation(self):
        self.assertIn("BLD005", self.by_rule)

    def test_comment_backslash_not_flagged(self):
        # The comment line ending with '\' must NOT trigger BLD005.
        bld005 = self.by_rule.get("BLD005", [])
        self.assertEqual(len(bld005), 1)

    def test_two_attribute_groups(self):
        self.assertIn("BLD008", self.by_rule)

    def test_unknown_attribute(self):
        self.assertIn("BLD007", self.by_rule)

    def test_comment_without_space(self):
        self.assertIn("BLD006", self.by_rule)

    def test_link_without_target(self):
        self.assertIn("BLD009", self.by_rule)

    def test_missing_file_flagged(self):
        self.assertIn("BLD011", self.by_rule)
        msgs = [f.message for f in self.by_rule["BLD011"]]
        self.assertTrue(any("nonexistent-binary-xyz" in m for m in msgs))

    def test_known_system_binary_not_flagged(self):
        msgs = [f.message for f in self.by_rule.get("BLD011", [])]
        self.assertFalse(any("seedres" in m for m in msgs))
        self.assertFalse(any("libm.so" in m for m in msgs))

    def test_bootstrap_missing_proc_and_startup(self):
        # No .bootstrap at all -> BLD002 only, not BLD003/BLD004.
        self.assertNotIn("BLD003", self.by_rule)
        self.assertNotIn("BLD004", self.by_rule)


class TestBootstrapContent(unittest.TestCase):
    def _write(self, content):
        path = os.path.join("/tmp", "qnx_doctor_test.bld")
        with open(path, "w") as handle:
            handle.write(content)
        return path

    def test_bootstrap_without_procnto(self):
        path = self._write("[virtual=x86_64] .bootstrap = {\n    startup-bios\n}\n")
        self.assertIn("BLD003", rules(validate_buildfile(path)))

    def test_bootstrap_without_startup(self):
        path = self._write("[virtual=x86_64] .bootstrap = {\n    procnto\n}\n")
        self.assertIn("BLD004", rules(validate_buildfile(path)))

    def test_complete_bootstrap_clean(self):
        path = self._write("[virtual=x86_64] .bootstrap = {\n"
                           "    startup-bios\n    procnto\n}\n")
        self.assertNotIn("BLD002", rules(validate_buildfile(path)))
        self.assertNotIn("BLD003", rules(validate_buildfile(path)))
        self.assertNotIn("BLD004", rules(validate_buildfile(path)))


if __name__ == "__main__":
    unittest.main()
