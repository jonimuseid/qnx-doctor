"""mkifs buildfile validation for qnx-doctor.

Implements the grammar rules from the QNX 8.0 mkifs documentation
(com.qnx.doc.neutrino.utilities, mkifs):

* each line: ``[attributes] file_specification`` (at most ONE bracket group)
* ``#`` starts a comment, but there must be a space before it
* a backslash (\\) may NOT be used to break long lines
* inline files: ``target={ contents }`` — braces must balance
* a bootable image needs a ``[virtual=...] .bootstrap = { startup-*,
  procnto, ... }`` section and usually a ``[+script] .script = { ... }``
* known attributes are listed in qnx_api.KNOWN_BUILDFILE_ATTRIBUTES;
  anything else is almost certainly a typo (mkifs silently ignores
  unknown attributes)

The validator never runs mkifs (that needs an SDP license key); it is a
static check, and it says so in its output.
"""

from __future__ import annotations

import os
import re

from .qnx_api import KNOWN_BUILDFILE_ATTRIBUTES, KNOWN_SYSTEM_BINARIES

# [attr1 attr2] file   — one bracket group, then the file spec.
_LINE_RE = re.compile(r"^\s*(?:\[([^\]]*)\]\s*)?(.*?)\s*$")
_ATTR_SPLIT_RE = re.compile(r"\s+")
_BOOTSTRAP_RE = re.compile(r"\.bootstrap\s*=")
_SCRIPT_RE = re.compile(r"\.script\s*=")


class BuildfileFinding:
    def __init__(self, rule: str, severity: str, line: int, message: str):
        self.rule = rule
        self.severity = severity  # "error" | "warning" | "info"
        self.line = line
        self.message = message

    def as_dict(self):
        return {"rule": self.rule, "severity": self.severity,
                "line": self.line, "message": self.message}


def validate_buildfile(path: str, project_root: str | None = None) -> list:
    """Validate a mkifs buildfile. Returns a list of BuildfileFinding."""
    with open(path, "r", encoding="utf-8", errors="replace") as handle:
        text = handle.read()
    lines = text.splitlines()
    findings: list = []

    # --- brace balance across the whole file (inline { } blocks) ---
    depth = 0
    brace_open_line = 0
    for idx, line in enumerate(lines, start=1):
        stripped = _strip_comment(line)
        for ch in stripped:
            if ch == "{":
                if depth == 0:
                    brace_open_line = idx
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth < 0:
                    findings.append(BuildfileFinding(
                        "BLD001", "error", idx,
                        "Unbalanced closing brace '}' (no matching '{')."))
                    depth = 0
    if depth > 0:
        findings.append(BuildfileFinding(
            "BLD001", "error", brace_open_line,
            f"Unbalanced opening brace '{{' opened on line {brace_open_line} "
            f"and never closed ({depth} open)."))

    has_bootstrap = bool(_BOOTSTRAP_RE.search(text))
    has_script = bool(_SCRIPT_RE.search(text))

    if not has_bootstrap:
        findings.append(BuildfileFinding(
            "BLD002", "error", 1,
            "No '.bootstrap' section: a bootable image needs "
            "[virtual=<cpu>,...] .bootstrap = { startup-*, procnto, ... }."))
    else:
        boot = _extract_section(text, ".bootstrap")
        if boot is not None:
            if not re.search(r"\bstartup-\w+", boot):
                findings.append(BuildfileFinding(
                    "BLD004", "error", 1,
                    "'.bootstrap' section has no startup-* program "
                    "(e.g. startup-bios, startup-apic)."))
            if "procnto" not in boot:
                findings.append(BuildfileFinding(
                    "BLD003", "error", 1,
                    "'.bootstrap' section has no procnto (the QNX kernel)."))

    if has_script:
        script = _extract_section(text, ".script")
        if script is not None and "reopen" not in script:
            findings.append(BuildfileFinding(
                "BLD010", "info", 1,
                "'.script' section has no 'reopen' command; the console "
                "may not be available after boot."))

    for idx, line in enumerate(lines, start=1):
        raw = line
        # BLD005: backslash line continuation is forbidden in buildfiles.
        # (Check the code part only: a backslash inside a comment is fine.)
        code_part = _strip_comment(raw).rstrip()
        if code_part.endswith("\\"):
            findings.append(BuildfileFinding(
                "BLD005", "error", idx,
                "Backslash line continuation is not allowed in mkifs "
                "buildfiles (use one entry per line)."))
        # BLD006: '#' comment without a preceding space.
        hash_pos = raw.find("#")
        if hash_pos > 0 and raw[hash_pos - 1] not in (" ", "\t"):
            findings.append(BuildfileFinding(
                "BLD006", "warning", idx,
                "Comment '#' must be preceded by a space in mkifs "
                "buildfiles."))
        # BLD008: two attribute groups on one line.
        groups = re.findall(r"\[[^\]]*\]", _strip_comment(raw))
        if len(groups) > 1:
            findings.append(BuildfileFinding(
                "BLD008", "error", idx,
                "Only one attribute group [...] is allowed per line "
                "(mkifs ignores the second group)."))
        if groups:
            attrs = _ATTR_SPLIT_RE.split(groups[0].strip("[]").strip())
            for attr in attrs:
                if not attr:
                    continue
                name = attr.lstrip("+-").split("=", 1)[0]
                if name and name not in KNOWN_BUILDFILE_ATTRIBUTES:
                    findings.append(BuildfileFinding(
                        "BLD007", "warning", idx,
                        f"Unknown buildfile attribute '{attr}' (mkifs "
                        f"silently ignores unknown attributes — likely a typo)."))
        # BLD009: [type=link] without target=source.
        if "[type=link]" in raw and "=" not in _strip_comment(raw).split("]", 1)[-1]:
            findings.append(BuildfileFinding(
                "BLD009", "warning", idx,
                "[type=link] needs 'target=source' (e.g. "
                "[type=link] /dev/console=/dev/ser1)."))

    # BLD011: plain file entries that exist neither in the project tree
    # nor in the stock QNX image binary list.
    if project_root:
        _check_missing_files(lines, project_root, findings)

    return findings


def _strip_comment(line: str) -> str:
    """Remove a trailing '# ...' comment (mkifs: '#' starts a comment)."""
    pos = line.find("#")
    return line[:pos] if pos >= 0 else line


def _extract_section(text: str, name: str) -> str | None:
    """Return the {...} body of a `.bootstrap = { ... }` style section."""
    match = re.search(re.escape(name) + r"\s*=\s*\{", text)
    if not match:
        return None
    depth = 0
    start = match.end() - 1
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1 : i]
    return text[start + 1 :]


def _check_missing_files(lines, project_root: str, findings: list) -> None:
    """BLD011: flag file entries that cannot be found anywhere."""
    known_files = set()
    for root, _dirs, files in os.walk(project_root):
        for name in files:
            known_files.add(name)
            # A binary built from a source file counts as present too:
            # "server" is produced from "server.c".
            stem, _ext = os.path.splitext(name)
            if stem:
                known_files.add(stem)
    # Only check entries at brace depth 0: lines inside a .bootstrap /
    # .script { ... } block are shell commands, not file entries.
    depth = 0
    for idx, line in enumerate(lines, start=1):
        stripped = _strip_comment(line).strip()
        depth_before = depth
        depth += stripped.count("{") - stripped.count("}")
        if depth_before > 0 or not stripped:
            continue
        if stripped.startswith("[") and "=" in stripped and "{" in stripped:
            continue
        match = _LINE_RE.match(stripped)
        if not match:
            continue
        spec = (match.group(2) or "").strip()
        if not spec or spec.startswith("{") or "=" in spec and spec.startswith("/"):
            continue
        # Skip section headers, assignments and inline content.
        if spec.startswith(".") or "{" in spec or "}" in spec:
            continue
        # Plain file entry: last token is the file name.
        tokens = spec.split()
        if not tokens:
            continue
        candidate = tokens[-1].strip()
        # A lone backslash is the (already flagged) continuation marker,
        # and a [type=link] entry is a path mapping, not a project file.
        if candidate == "\\":
            continue
        if "type=link" in _strip_comment(line):
            continue
        if "/" in candidate:
            candidate = os.path.basename(candidate)
        if not candidate or candidate in KNOWN_SYSTEM_BINARIES:
            continue
        if candidate.endswith((".so", ".so.1", ".so.2")) and candidate.split(".so")[0] in KNOWN_SYSTEM_BINARIES:
            continue
        if candidate not in known_files:
            findings.append(BuildfileFinding(
                "BLD011", "warning", idx,
                f"File '{candidate}' is listed in the buildfile but was "
                f"not found in the project tree (and is not a stock QNX "
                f"system binary)."))
