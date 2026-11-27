"""Tests for the qnx-doctor scanner (comment/string stripping, call
detection, MsgReceive reply analysis, sigevent and ability checks)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from qnx_doctor.scanner import FileScan, strip_code


class TestStripCode(unittest.TestCase):
    def test_line_comment_removed(self):
        code = "int x; // epoll_create1(0)\n"
        self.assertNotIn("epoll_create1", strip_code(code))

    def test_block_comment_removed(self):
        code = "/* MsgReceive(chid, &m, sizeof(m), &i); */\nint y;\n"
        self.assertNotIn("MsgReceive", strip_code(code))

    def test_string_literal_removed(self):
        code = 'printf("call fork() here");\n'
        self.assertNotIn("fork", strip_code(code))

    def test_char_literal_removed(self):
        code = "char c = 'x';\n"
        self.assertNotIn("'x'", strip_code(code))

    def test_multiline_block_comment_preserves_lines(self):
        code = "int a;\n/* one\ntwo */\nint b;\n"
        stripped = strip_code(code)
        self.assertEqual(stripped.count("\n"), code.count("\n"))

    def test_code_preserved(self):
        code = "int x = MsgSend(coid, &m, 1, &r, 1);\n"
        self.assertIn("MsgSend", strip_code(code))


class TestFindCalls(unittest.TestCase):
    def test_qnx_call_found_with_line(self):
        scan = FileScan("a.c", "int x;\nChannelCreate(0);\n")
        self.assertEqual(scan.qnx_calls[0][0], "ChannelCreate")
        self.assertEqual(scan.qnx_calls[0][2], 2)

    def test_call_in_comment_not_found(self):
        scan = FileScan("a.c", "// ChannelCreate(0)\nint x;\n")
        self.assertEqual(scan.qnx_calls, [])

    def test_call_in_string_not_found(self):
        scan = FileScan("a.c", 'printf("ChannelCreate");\n')
        self.assertEqual(scan.qnx_calls, [])

    def test_portability_call_found(self):
        scan = FileScan("a.c", "int fd = epoll_create1(0);\n")
        self.assertEqual(scan.portability[0][0], "epoll_create1")

    def test_review_call_found(self):
        scan = FileScan("a.c", "if (fork() == 0) _exit(0);\n")
        self.assertEqual(scan.review_calls[0][0], "fork")


class TestMsgReceiveReply(unittest.TestCase):
    def test_reply_present_is_clean(self):
        code = """
int f(int chid) {
    char m[64];
    int rcvid = MsgReceive(chid, m, sizeof(m), NULL);
    MsgReply(rcvid, EOK, "ok", 3);
    return 0;
}
"""
        scan = FileScan("a.c", code)
        self.assertEqual(scan.msg_receive_without_reply(), [])

    def test_reply_missing_is_flagged(self):
        code = """
int f(int chid) {
    char m[64];
    int rcvid = MsgReceive(chid, m, sizeof(m), NULL);
    printf("%s", m);
    return 0;
}
"""
        scan = FileScan("a.c", code)
        problems = scan.msg_receive_without_reply()
        self.assertEqual(len(problems), 1)
        self.assertEqual(problems[0][0], "f")

    def test_dispatch_loop_excluded(self):
        code = """
int main(void) {
    dispatch_t *dpp = dispatch_create();
    dispatch_context_t *ctp = dispatch_context_alloc(dpp);
    for (;;) {
        ctp = dispatch_block(ctp);
        dispatch_handler(ctp);
    }
}
"""
        scan = FileScan("a.c", code)
        # No MsgReceive at all, so nothing to flag.
        self.assertEqual(scan.msg_receive_without_reply(), [])


class TestSigeventAndAbility(unittest.TestCase):
    def test_unregistered_sigevent_flagged(self):
        code = """
struct sigevent ev;
SIGEV_PULSE_INIT(&ev, 0, SIGEV_PULSE_PRIO_INHERIT, 1, 0);
"""
        scan = FileScan("a.c", code)
        self.assertEqual(len(scan.unregistered_sigevents()), 1)

    def test_registered_sigevent_clean(self):
        code = """
struct sigevent ev;
SIGEV_PULSE_INIT(&ev, 0, SIGEV_PULSE_PRIO_INHERIT, 1, 0);
MsgRegisterEvent(&ev, 0);
"""
        scan = FileScan("a.c", code)
        self.assertEqual(scan.unregistered_sigevents(), [])

    def test_interrupt_without_ability_flagged(self):
        code = "int id = InterruptAttach(4, NULL, NULL, 0, 0);\n"
        scan = FileScan("a.c", code)
        problems = scan.missing_abilities()
        self.assertEqual(len(problems), 1)
        self.assertEqual(problems[0][0], "InterruptAttach")
        self.assertIn("AID_INTERRUPT", problems[0][1])

    def test_interrupt_with_ability_clean(self):
        code = """
procmgr_ability(0, PROCMGR_ADN_NONROOT | PROCMGR_AOP_ALLOW |
                   PROCMGR_AID_INTERRUPT | PROCMGR_AID_EOL);
int id = InterruptAttach(4, NULL, NULL, 0, 0);
"""
        scan = FileScan("a.c", code)
        self.assertEqual(scan.missing_abilities(), [])


if __name__ == "__main__":
    unittest.main()
