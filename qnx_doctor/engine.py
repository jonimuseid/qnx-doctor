"""Check engine for qnx-doctor: run every analysis over a project tree
and collect findings (errors / warnings / info) plus an inventory of
the QNX APIs the project actually uses.
"""

from __future__ import annotations

import os

from .buildfile import validate_buildfile
from .project import ProjectInfo
from .qnx_api import API_BY_NAME, PORTABILITY_RISKS, REVIEW_CALLS
from .rules import RULES
from .scanner import C_EXTS, FileScan


class Finding:
    def __init__(self, rule, severity, path, line, message, detail=""):
        self.rule = rule
        self.severity = severity
        self.path = path
        self.line = line
        self.message = message
        self.detail = detail

    def as_dict(self):
        return {"rule": self.rule, "severity": self.severity,
                "path": self.path, "line": self.line,
                "message": self.message, "detail": self.detail}


class CheckResult:
    def __init__(self, root: str):
        self.root = root
        self.findings: list = []
        self.inventory = {}     # category -> {function: [locations]}
        self.project: ProjectInfo | None = None
        self.files_scanned = 0

    @property
    def errors(self):
        return [f for f in self.findings if f.severity == "error"]

    @property
    def warnings(self):
        return [f for f in self.findings if f.severity == "warning"]

    @property
    def infos(self):
        return [f for f in self.findings if f.severity == "info"]

    def worst_exit_code(self) -> int:
        if self.errors:
            return 2
        if self.warnings:
            return 1
        return 0

    def as_dict(self):
        return {
            "root": self.root,
            "build_system": self.project.build_system if self.project else "unknown",
            "platforms": self.project.platforms if self.project else [],
            "markers": [{"marker": m, "detail": d} for m, d in (self.project.markers if self.project else [])],
            "files_scanned": self.files_scanned,
            "errors": len(self.errors),
            "warnings": len(self.warnings),
            "infos": len(self.infos),
            "findings": [f.as_dict() for f in self.findings],
            "inventory": {cat: {fn: locs for fn, locs in funcs.items()}
                          for cat, funcs in self.inventory.items()},
        }


def check_project(root: str) -> CheckResult:
    """Run all checks over the project rooted at `root`."""
    result = CheckResult(root)
    project = ProjectInfo(root)
    result.project = project

    # -- project structure --------------------------------------------------
    if not project.markers and not project.qnx_env_refs and not project.uses_qcc:
        title, doc = _rule_text("PRJ001")
        result.findings.append(Finding(
            "PRJ001", "error", ".", 0, title, doc))
    if project.uses_plain_gcc_for_qnx:
        title, doc = _rule_text("PRJ002")
        result.findings.append(Finding(
            "PRJ002", "warning", "Makefile", 0, title, doc))
    if project.build_system in ("make", "cmake") and not project.platforms:
        title, doc = _rule_text("PRJ004")
        result.findings.append(Finding(
            "PRJ004", "warning", ".", 0, title, doc))
    has_pinfo = any(m[0].endswith((".pinfo", ".use")) for m in project.markers)
    if project.markers and not has_pinfo:
        title, doc = _rule_text("PRJ003")
        result.findings.append(Finding(
            "PRJ003", "info", ".", 0, title, doc))
    if not project.buildfiles:
        title, doc = _rule_text("PRJ005")
        result.findings.append(Finding(
            "PRJ005", "info", ".", 0, title, doc))

    # -- buildfiles ---------------------------------------------------------
    for rel in project.buildfiles:
        full = os.path.join(root, rel)
        for item in validate_buildfile(full, project_root=root):
            _sev, title, _doc, _url = RULES[item.rule]
            result.findings.append(Finding(
                item.rule, item.severity, rel, item.line,
                f"{title}: {item.message}"))

    # -- C/C++ sources ------------------------------------------------------
    for rel in project.c_sources:
        full = os.path.join(root, rel)
        try:
            with open(full, "r", encoding="utf-8", errors="replace") as handle:
                text = handle.read()
        except OSError:
            continue
        result.files_scanned += 1
        scan = FileScan(rel, text)

        for name, category, line, _col in scan.qnx_calls:
            result.inventory.setdefault(category, {}).setdefault(name, []).append(
                f"{rel}:{line}")
        for name, line, _col in scan.portability:
            alt, _basis = PORTABILITY_RISKS[name]
            title, _doc = _rule_text("API001")
            result.findings.append(Finding(
                "API001", "warning", rel, line,
                f"{title}: {name}() — {alt}."))
        for name, line, _col in scan.review_calls:
            alt, _basis = REVIEW_CALLS[name]
            title, _doc = _rule_text("API002")
            result.findings.append(Finding(
                "API002", "info", rel, line,
                f"{title}: {name}() — {alt}."))
        for fname, line in scan.msg_receive_without_reply():
            title, _doc = _rule_text("API003")
            result.findings.append(Finding(
                "API003", "warning", rel, line,
                f"{title}: {fname}() calls MsgReceive* but never replies."))
        for line in scan.unregistered_sigevents():
            title, _doc = _rule_text("API004")
            result.findings.append(Finding(
                "API004", "warning", rel, line,
                f"{title}: SIGEV_* event initialized without "
                f"MsgRegisterEvent()."))
        for name, ability, line in scan.missing_abilities():
            title, _doc = _rule_text("API005")
            result.findings.append(Finding(
                "API005", "warning", rel, line,
                f"{title}: {name}() needs {ability} via "
                f"procmgr_ability()."))

    # -- inventory-only findings (info) -------------------------------------
    # (kept out of the finding list; the inventory section covers it)

    result.findings.sort(key=lambda f: ({"error": 0, "warning": 1, "info": 2}[f.severity],
                                        f.path, f.line))
    return result


def _rule_text(rule_id: str):
    severity, title, doc, _url = RULES[rule_id]
    return title, doc
