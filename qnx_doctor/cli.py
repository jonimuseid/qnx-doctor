"""Command line interface for qnx-doctor.

Usage:
  qnx-doctor check [PATH] [--format text|json|html] [--output FILE]
                   [--severity error|warning|info] [--no-color]
  qnx-doctor init [DIR] [--name NAME]
  qnx-doctor rules
  qnx-doctor version

Exit codes: 0 clean, 1 warnings found, 2 errors found, 3 usage error.
"""

from __future__ import annotations

import argparse
import os
import sys

from . import __version__
from .engine import check_project
from .init import scaffold
from .report import render_html, render_json, render_text
from .rules import RULES


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="qnx-doctor",
        description="Audit a QNX 8.0 project on the host: structure, "
                    "QNX API inventory, portability pitfalls, mkifs "
                    "buildfile validation.")
    sub = parser.add_subparsers(dest="command")

    check = sub.add_parser("check", help="Audit a project directory")
    check.add_argument("path", nargs="?", default=".",
                       help="Project directory to audit (default: .)")
    check.add_argument("--format", choices=["text", "json", "html"],
                       default="text", help="Report format (default: text)")
    check.add_argument("--output", metavar="FILE",
                       help="Write the report to FILE instead of stdout")
    check.add_argument("--severity", choices=["error", "warning", "info"],
                       default="info",
                       help="Minimum severity to show (default: info)")
    check.add_argument("--no-color", action="store_true",
                       help="Disable coloured output")

    init = sub.add_parser("init", help="Scaffold a minimal QNX 8.0 project")
    init.add_argument("dir", nargs="?", default=".",
                      help="Directory to scaffold into (default: .)")
    init.add_argument("--name", default="hello-qnx",
                      help="Project name (default: hello-qnx)")

    sub.add_parser("rules", help="List the rule catalog")
    sub.add_parser("version", help="Print the version")
    return parser


def _filter_by_severity(result, minimum: str):
    order = {"error": 0, "warning": 1, "info": 2}
    keep = order[minimum]
    result.findings = [f for f in result.findings if order[f.severity] <= keep]
    return result


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "version":
        print(f"qnx-doctor {__version__}")
        return 0

    if args.command == "rules":
        for rule_id in sorted(RULES):
            severity, title, doc, url = RULES[rule_id]
            print(f"{rule_id} [{severity}] {title}\n    {doc}\n    {url}\n")
        return 0

    if args.command == "init":
        target = os.path.abspath(args.dir)
        created = scaffold(target, args.name)
        print(f"Scaffolded '{args.name}' in {target}:")
        for rel in created:
            print(f"  {rel}")
        print("Note: building it needs QNX SDP 8.0 (free via QNX "
              "Everywhere). Run `qnx-doctor check <dir>` to audit it.")
        return 0

    if args.command == "check":
        root = os.path.abspath(args.path)
        if not os.path.isdir(root):
            print(f"qnx-doctor: not a directory: {args.path}", file=sys.stderr)
            return 3
        result = check_project(root)
        _filter_by_severity(result, args.severity)
        if args.format == "json":
            text = render_json(result)
        elif args.format == "html":
            text = render_html(result)
        else:
            text = render_text(result, use_color=not args.no_color and sys.stdout.isatty())
        if args.output:
            with open(args.output, "w", encoding="utf-8") as handle:
                handle.write(text)
            print(f"Report written to {args.output}")
        else:
            print(text)
        return result.worst_exit_code()

    parser.print_help()
    return 3
