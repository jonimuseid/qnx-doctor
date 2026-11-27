"""Report renderers for qnx-doctor: terminal text, JSON, single-file HTML."""

from __future__ import annotations

import html
import json

from .rules import RULES

_SEV_ORDER = {"error": 0, "warning": 1, "info": 2}
_SEV_LABEL = {"error": "ERROR", "warning": "WARN", "info": "INFO"}


def render_text(result, use_color: bool = True) -> str:
    lines = []
    color = use_color
    n_err, n_warn, n_info = len(result.errors), len(result.warnings), len(result.infos)
    status = "FAIL" if n_err else ("WARN" if n_warn else "OK")
    lines.append(f"qnx-doctor: {result.root}")
    lines.append(
        f"build: {result.project.build_system}  "
        f"platforms: {', '.join(result.project.platforms) or 'none found'}  "
        f"files scanned: {result.files_scanned}")
    lines.append(f"result: {status}  ({n_err} errors, {n_warn} warnings, {n_info} info)")
    lines.append("")

    if result.project.markers:
        lines.append("QNX markers found:")
        for marker, detail in result.project.markers:
            lines.append(f"  + {marker} — {detail}")
        lines.append("")

    if result.inventory:
        lines.append("QNX API inventory:")
        for category in sorted(result.inventory):
            funcs = result.inventory[category]
            names = ", ".join(sorted(funcs))
            lines.append(f"  [{category}] {names}")
        lines.append("")

    if result.findings:
        lines.append("Findings:")
        for f in result.findings:
            label = _SEV_LABEL[f.severity]
            loc = f"{f.path}:{f.line}" if f.line else f.path
            lines.append(f"  [{label}] {f.rule} {loc} — {f.message}")
            if f.detail:
                lines.append(f"          {f.detail}")
    else:
        lines.append("No findings — the project looks clean.")
    lines.append("")
    lines.append("Note: qnx-doctor is a static host-side audit. It does not "
                "run mkifs or qcc (those need a QNX SDP license).")
    return "\n".join(lines)


def render_json(result) -> str:
    return json.dumps(result.as_dict(), indent=2)


def render_html(result) -> str:
    esc = html.escape
    n_err, n_warn, n_info = len(result.errors), len(result.warnings), len(result.infos)
    status = "FAIL" if n_err else ("WARN" if n_warn else "OK")
    status_cls = {"FAIL": "bad", "WARN": "warn", "OK": "good"}[status]

    rows = []
    for f in result.findings:
        _sev, _title, _doc, url = RULES[f.rule]
        rows.append(
            f'<tr class="{f.severity}"><td>{f.severity.upper()}</td>'
            f'<td><a href="{url}">{f.rule}</a></td>'
            f'<td>{esc(f.path)}:{f.line}</td>'
            f'<td>{esc(f.message)}<br><small>{esc(f.detail)}</small></td></tr>')
    inv_rows = []
    for category in sorted(result.inventory):
        for name in sorted(result.inventory[category]):
            locs = ", ".join(result.inventory[category][name])
            inv_rows.append(
                f"<tr><td>{esc(category)}</td><td><code>{esc(name)}</code></td>"
                f"<td>{esc(locs)}</td></tr>")
    markers = "".join(
        f"<li><code>{esc(m)}</code> — {esc(d)}</li>" for m, d in result.project.markers)

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>qnx-doctor report — {esc(result.root)}</title>
<style>
body{{font-family:system-ui,sans-serif;max-width:960px;margin:2em auto;padding:0 1em;color:#1a1a1a}}
h1{{font-size:1.4em}} .badge{{display:inline-block;padding:.2em .6em;border-radius:4px;color:#fff;font-weight:700}}
.good{{background:#1a7f37}} .warn{{background:#b45309}} .bad{{background:#b91c1c}}
table{{border-collapse:collapse;width:100%;margin:1em 0}} td,th{{border:1px solid #ddd;padding:.4em .6em;text-align:left;vertical-align:top}}
tr.error td:first-child{{color:#b91c1c;font-weight:700}} tr.warning td:first-child{{color:#b45309;font-weight:700}} tr.info td:first-child{{color:#555}}
code{{background:#f3f4f6;padding:.1em .3em;border-radius:3px}} small{{color:#555}}
</style></head><body>
<h1>qnx-doctor report</h1>
<p><strong>Project:</strong> <code>{esc(result.root)}</code><br>
<strong>Build system:</strong> {esc(result.project.build_system)} &nbsp;
<strong>Platforms:</strong> {esc(", ".join(result.project.platforms) or "none found")} &nbsp;
<strong>Files scanned:</strong> {result.files_scanned}</p>
<p><span class="badge {status_cls}">{status}</span> &nbsp;
{n_err} errors, {n_warn} warnings, {n_info} info</p>
<h2>QNX markers</h2><ul>{markers or "<li>none found</li>"}</ul>
<h2>QNX API inventory</h2>
<table><tr><th>Category</th><th>Function</th><th>Locations</th></tr>
{''.join(inv_rows) or '<tr><td colspan="3">No QNX API calls found.</td></tr>'}</table>
<h2>Findings</h2>
<table><tr><th>Severity</th><th>Rule</th><th>Location</th><th>Message</th></tr>
{''.join(rows) or '<tr><td colspan="4">No findings — the project looks clean.</td></tr>'}</table>
<p><small>qnx-doctor is a static host-side audit. It does not run mkifs or
qcc (those need a QNX SDP license). Rule links point at the QNX 8.0 public
documentation or the hackathon rules.</small></p>
</body></html>
"""
