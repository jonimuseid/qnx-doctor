"""Source scanning for qnx-doctor.

Reads C/C++ sources as *text* (never executes them) and finds:
  * #include of QNX-specific headers
  * calls to QNX-specific APIs (with file:line)
  * calls to Linux-only APIs that do not exist on QNX
  * review-worthy calls (fork, system, ...)
  * _QNX_SOURCE / _NTO_* markers
  * MsgReceive() without a MsgReply() in the same function (reply-blocked
    clients are a classic QNX bug)
  * SIGEV_PULSE / SIGEV_SIGNAL events that are never registered with
    MsgRegisterEvent() (QNX 7.1+ requires registered events by default)
  * privileged calls without a matching procmgr_ability() in the file

Comment stripping keeps line numbers intact so every finding points at
the exact line in the original file.
"""

from __future__ import annotations

import re

from .qnx_api import (
    ABILITY_MAP,
    API_BY_NAME,
    PORTABILITY_RISKS,
    QNX_HEADERS,
    REVIEW_CALLS,
)

C_EXTS = {".c", ".h", ".cc", ".cpp", ".cxx", ".hh", ".hpp", ".C"}

# ---------------------------------------------------------------------------
# Comment / string stripping (line-preserving)
# ---------------------------------------------------------------------------
_TOKEN_RE = re.compile(
    r"""
    (?P<comment>//[^\n]*)                       # // line comment
  | (?P<block>/\*.*?\*/)                        # /* block comment */
  | (?P<string>"(?:\\.|[^"\\])*")               # "string literal"
  | (?P<char>'(?:\\.|[^'\\])*')                 # 'c' char literal
    """,
    re.VERBOSE | re.DOTALL,
)


def strip_code(text: str) -> str:
    """Replace comments/strings with spaces, preserving newlines and offsets."""

    def _repl(match: re.Match) -> str:
        token = match.group(0)
        # Keep newlines so line numbers survive; blank everything else.
        return "".join("\n" if ch == "\n" else " " for ch in token)

    return _TOKEN_RE.sub(_repl, text)


def find_calls(code: str, names) -> list:
    """Return [(name, line_no, col)] for calls ``name(`` in stripped code."""
    hits = []
    names = sorted(names, key=len, reverse=True)
    pattern = re.compile(r"\b(" + "|".join(re.escape(n) for n in names) + r")\s*\(")
    for match in pattern.finditer(code):
        line_no = code.count("\n", 0, match.start()) + 1
        col = match.start() - code.rfind("\n", 0, match.start())
        hits.append((match.group(1), line_no, col))
    return hits


# ---------------------------------------------------------------------------
# Per-file scan result
# ---------------------------------------------------------------------------
class FileScan:
    def __init__(self, path: str, text: str):
        self.path = path
        self.text = text
        self.code = strip_code(text)
        self.lines = text.splitlines()
        self.qnx_headers: list = []      # [(header, line)]
        self.qnx_calls: list = []        # [(name, category, line, col)]
        self.portability: list = []      # [(name, line, col)]
        self.review_calls: list = []     # [(name, line, col)]
        self.has_qnx_source = False
        self.defines: list = []          # [(name, line)]
        self._scan()

    def _scan(self) -> None:
        include_re = re.compile(r'^\s*#\s*include\s*[<"]([^>"]+)[>"]', re.MULTILINE)
        for match in include_re.finditer(self.code):
            header = match.group(1)
            line = self.code.count("\n", 0, match.start()) + 1
            if header in QNX_HEADERS:
                self.qnx_headers.append((header, line))

        define_re = re.compile(r"^\s*#\s*define\s+(_QNX_SOURCE|_NTO_[A-Z_]+)\b", re.MULTILINE)
        for match in define_re.finditer(self.code):
            line = self.code.count("\n", 0, match.start()) + 1
            self.defines.append((match.group(1), line))
            if match.group(1) == "_QNX_SOURCE":
                self.has_qnx_source = True

        for name, line, col in find_calls(self.code, API_BY_NAME):
            category, _header, _note = API_BY_NAME[name]
            self.qnx_calls.append((name, category, line, col))
        for name, line, col in find_calls(self.code, PORTABILITY_RISKS):
            self.portability.append((name, line, col))
        for name, line, col in find_calls(self.code, REVIEW_CALLS):
            self.review_calls.append((name, line, col))

    # -- structural analyses ------------------------------------------------
    def functions(self) -> list:
        """Rough function spans: [(name, start_line, end_line)].

        Heuristic only (brace matching from the line that opens a function
        body). Good enough for the MsgReceive/MsgReply pairing check.
        """
        spans = []
        func_re = re.compile(
            r"^(?:[A-Za-z_][\w\s\*\(\)\,]*?)\b([A-Za-z_]\w*)\s*\([^;]*\)\s*\{",
            re.MULTILINE,
        )
        for match in func_re.finditer(self.code):
            name = match.group(1)
            if name in ("if", "for", "while", "switch", "return", "sizeof"):
                continue
            start = self.code.count("\n", 0, match.start()) + 1
            # Find the opening brace and match it.
            brace = self.code.find("{", match.start())
            depth = 0
            end = start
            for i in range(brace, len(self.code)):
                ch = self.code[i]
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        end = self.code.count("\n", 0, i) + 1
                        break
            spans.append((name, start, end))
        return spans

    def msg_receive_without_reply(self) -> list:
        """[(function, line)] where MsgReceive* is used but no MsgReply* follows
        in the same function body. dispatch_handler() based loops are
        excluded (the dispatch library replies for you)."""
        findings = []
        code = self.code
        if "dispatch_handler" in code:
            return findings  # dispatch framework handles replies
        recv_names = {"MsgReceive", "MsgReceivev", "MsgReceivePulse"}
        reply_names = {"MsgReply", "MsgReplyv", "MsgError"}
        for fname, start, end in self.functions():
            body_lines = self.lines[start - 1 : end]
            body = "\n".join(body_lines)
            stripped = strip_code(body)
            recvs = [ln for ln in re.finditer(r"\bMsgReceive\w*\s*\(", stripped)]
            replies = [ln for ln in re.finditer(r"\bMsgReply\w*\s*\(|\bMsgError\s*\(", stripped)]
            if recvs and not replies:
                # First MsgReceive line within the function.
                first = recvs[0]
                line_no = start + stripped.count("\n", 0, first.start())
                findings.append((fname, line_no))
        return findings

    def unregistered_sigevents(self) -> list:
        """[(line)] for SIGEV_* event initializations with no
        MsgRegisterEvent() anywhere in the file.

        QNX 7.1+: by default only registered events may be used
        (MsgRegisterEvent documentation, qnx.com/developers/docs/8.0).
        """
        if "MsgRegisterEvent" in self.code:
            return []
        sigev_re = re.compile(r"\bSIGEV_(PULSE|SIGNAL|THREAD|INTR)_INIT\b")
        lines = []
        for match in sigev_re.finditer(self.code):
            lines.append(self.code.count("\n", 0, match.start()) + 1)
        return lines

    def missing_abilities(self) -> list:
        """[(call, ability, line)] for privileged calls whose required
        procmgr ability never appears in a procmgr_ability() call in the
        same file."""
        findings = []
        ability_calls = set(re.findall(r"PROCMGR_AID_[A-Z_]+", self.code))
        # Also accept the ability granted via a variable / macro list.
        for call, (ability, _note) in ABILITY_MAP.items():
            for name, line, _col in find_calls(self.code, [call]):
                if ability not in ability_calls:
                    findings.append((name, ability, line))
        return findings
