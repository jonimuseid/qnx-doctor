"""Tests for project structure detection and the full check engine."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from qnx_doctor.engine import check_project
from qnx_doctor.project import ProjectInfo

FIX = os.path.join(os.path.dirname(__file__), "fixtures")


class TestProjectDetection(unittest.TestCase):
    def test_good_qnx_make(self):
        info = ProjectInfo(os.path.join(FIX, "good-qnx"))
        self.assertEqual(info.build_system, "make")
        self.assertTrue(info.uses_qcc)
        self.assertIn("aarch64le", info.platforms)
        self.assertIn("good.bld", info.buildfiles)
        self.assertTrue(any(m[0] == "server.pinfo" for m in info.markers))
        self.assertTrue(any(v == "QNX_TARGET" for v, _f, _l in info.qnx_env_refs))

    def test_cmake_qnx(self):
        info = ProjectInfo(os.path.join(FIX, "cmake-qnx"))
        self.assertEqual(info.build_system, "cmake")
        self.assertIn("aarch64le", info.platforms)
        self.assertTrue(any("CMAKE_SYSTEM_NAME QNX" in m[1] for m in info.markers))

    def test_plain_c_is_not_qnx(self):
        info = ProjectInfo(os.path.join(FIX, "plain-c"))
        self.assertEqual(info.build_system, "make")
        self.assertFalse(info.uses_qcc)
        self.assertEqual(info.markers, [])
        self.assertEqual(info.platforms, [])


class TestEngineOnFixtures(unittest.TestCase):
    def _rules(self, result):
        return {f.rule for f in result.findings}

    def test_good_qnx_is_clean(self):
        result = check_project(os.path.join(FIX, "good-qnx"))
        self.assertEqual(result.errors, [], [f.as_dict() for f in result.findings])
        self.assertEqual(result.warnings, [], [f.as_dict() for f in result.findings])
        self.assertEqual(result.worst_exit_code(), 0)
        # Inventory: server uses ChannelCreate/name_attach/MsgReceive/MsgReply.
        ipc = result.inventory.get("ipc", {})
        for name in ("ChannelCreate", "name_attach", "MsgReceive", "MsgReply"):
            self.assertIn(name, ipc, list(ipc))
        # Client uses name_open + MsgSend.
        self.assertIn("name_open", ipc)
        self.assertIn("MsgSend", ipc)

    def test_bad_qnx_finds_everything(self):
        result = check_project(os.path.join(FIX, "bad-qnx"))
        rules = self._rules(result)
        self.assertIn("API001", rules)   # epoll + inotify
        self.assertIn("API002", rules)   # fork
        self.assertIn("API003", rules)   # MsgReceive without reply
        self.assertIn("API004", rules)   # unregistered sigevent
        self.assertIn("API005", rules)   # InterruptAttach without ability
        self.assertIn("BLD002", rules)   # no .bootstrap
        self.assertIn("PRJ004", rules)   # no target CPU declared
        self.assertTrue(len(result.errors) >= 2)
        self.assertEqual(result.worst_exit_code(), 2)
        # epoll and inotify both reported, with the QNX alternative.
        api1 = [f for f in result.findings if f.rule == "API001"]
        self.assertTrue(any("epoll_create1" in f.message for f in api1))
        self.assertTrue(any("inotify_init" in f.message for f in api1))
        self.assertTrue(any("ionotify" in f.message for f in api1))

    def test_plain_c_gets_prj001(self):
        result = check_project(os.path.join(FIX, "plain-c"))
        self.assertIn("PRJ001", self._rules(result))
        self.assertEqual(result.worst_exit_code(), 2)

    def test_cmake_qnx_sigevent_flagged(self):
        # The cmake fixture's main.c builds an unregistered pulse event.
        result = check_project(os.path.join(FIX, "cmake-qnx"))
        self.assertIn("API004", self._rules(result))
        # But slog2 + TimerCreate are real QNX inventory entries.
        self.assertIn("slog2_register", result.inventory.get("logging", {}))
        self.assertIn("TimerCreate", result.inventory.get("timing", {}))


if __name__ == "__main__":
    unittest.main()
