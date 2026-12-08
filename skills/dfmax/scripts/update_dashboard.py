#!/usr/bin/env python3
"""DFMAX dashboard updater.

Writes <root>/dfmax/dashboard/status.md (regenerated from a fixed template on
every run — never crashes on a corrupt/absent status file), appends one line
to <root>/dfmax/dashboard/runlog.md, and regenerates the self-contained
<root>/dfmax/dashboard/dashboard.html page.

Usage:
    python update_dashboard.py [--root <project_root>] --state <STATE> [--detail "<one line>"] [--plan "<path>"] [--publish <folder>]

STATE is one of: step0-config, step1-brainstorm, step2-requirements,
step3-branch, step4-coding, step5-testing, step6-iterating, step7-documenting,
step8-commit, done, failed:<any step state>, or skipped:<any step state>.

Steps marked `[disabled]` in the config checklist (`<root>/dfmax/config.md`, lines
like `- [disabled] Step 3 — Branch (...)`) are rendered as `⊘ disabled` on every
update — from the first one, before the step is ever reached — and are never marked
done, not even at `--state done`.

Exit codes: 0 on success, 2 if --root does not exist, if --state is invalid,
if dashboard.html could not be written, or if --publish failed.
Stdlib only.
"""

import argparse
import html
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path

STATES = [
    "step0-config",
    "step1-brainstorm",
    "step2-requirements",
    "step3-branch",
    "step4-coding",
    "step5-testing",
    "step6-iterating",
    "step7-documenting",
    "step8-commit",
    "done",
]

# Steps that may legitimately run more than once (iterate loops): in the HTML
# detail cards, earlier repeats are collapsed, only the last run is expanded.
REPEATABLE_STEPS = ("step4-coding", "step5-testing", "step6-iterating")

STATUS_TEMPLATE = """# DFMAX Dashboard — {project_name}

- **Current state:** {state}
- **Last update:** {timestamp}
- **Detail:** {detail}
- **Plan:** {plan}

## Step table

| Step | State |
|------|-------|
| 0 — Config | {step0-config} |
| 1 — Brainstorm | {step1-brainstorm} |
| 2 — Requirements | {step2-requirements} |
| 3 — Branch | {step3-branch} |
| 4 — Coding | {step4-coding} |
| 5 — Testing | {step5-testing} |
| 6 — Iterating | {step6-iterating} |
| 7 — Documenting | {step7-documenting} |
| 8 — Commit | {step8-commit} |

Resume point: the **Current state** above (or, after a failure, the recorded
`failed:<step>` state). See `references/user-guide.md` in the dfmax skill for
how to resume.
"""

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta http-equiv="refresh" content="10">
<title>DFMAX Dashboard — {project_name}</title>
<style>
body {{ font-family: system-ui, sans-serif; margin: 2rem; color: #222; }}
h1, h2, h3 {{ font-weight: 600; }}
h2 {{ border-bottom: 1px solid #ccc; padding-bottom: 0.2rem; }}
table {{ border-collapse: collapse; margin: 0.5rem 0 1.5rem; }}
th, td {{ border: 1px solid #999; padding: 0.3rem 0.7rem; text-align: left; }}
th {{ background: #f0f0f0; }}
details {{ margin: 0.2rem 0; }}
summary {{ cursor: pointer; color: #555; }}
</style>
</head>
<body>
<h1>DFMAX Dashboard — {project_name}</h1>
<p><strong>Current state:</strong> {state}</p>
<p><strong>Last update:</strong> {timestamp}</p>
<p><strong>Detail:</strong> {detail}</p>
<p><strong>Plan:</strong> {plan}</p>
<h2>Steps</h2>
<table>
<thead><tr><th>Step</th><th>State</th></tr></thead>
<tbody>
{rows}</tbody>
</table>
<h2>Step details</h2>
{cards}
<h2>Run log</h2>
<table>
<thead><tr><th>Time</th><th>State</th><th>Detail</th></tr></thead>
<tbody>
{log_rows}</tbody>
</table>
</body>
</html>
"""

ROW_SYMBOLS = {
    "done": "✓ done",
    "current": "→ current",
    "failed": "✗ failed",
    "skipped": "⊘ skipped",
    "disabled": "⊘ disabled",
    "pending": "· pending",
}


def valid_state(state: str) -> bool:
    if state in STATES:
        return True
    for prefix in ("failed:", "skipped:"):
        if state.startswith(prefix):
            step = state[len(prefix):]
            return step in STATES and step != "done"
    return False


def step_label(state: str) -> str:
    """Human label for a step state, e.g. 'step0-config' -> '0 — Config'."""
    return f"{STATES.index(state)} — {state.split('-', 1)[1].capitalize()}"


def carried_markers(status_path: Path) -> dict:
    """Read the existing status.md and return {step_state: marker} for steps
    already recorded as 'skipped' or 'failed'. Those markers are terminal:
    they survive later updates and are never overwritten by the new state's
    'prior = done' rule."""
    markers = {}
    try:
        text = status_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return markers
    for line in text.splitlines():
        parts = [p.strip() for p in line.strip().strip("|").split("|")]
        if len(parts) != 2:
            continue
        name, state = parts
        if state in ("skipped", "failed") and name[:1].isdigit():
            idx = int(name[0])
            if 0 <= idx < len(STATES) - 1:
                markers[STATES[idx]] = state
    return markers


def disabled_steps_from_config(config_path: Path) -> set:
    """Read the config checklist and return the step states marked '[disabled]'
    (lines like '- [disabled] Step 3 — Branch (...)'). Disabled steps render as
    '⊘ disabled' from the first dashboard update onward — they are never marked
    done, even at '--state done'. Recomputed on every run: un-disabling a step
    in the config makes the dashboard show it normally again."""
    disabled = set()
    try:
        text = config_path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return disabled
    for line in text.splitlines():
        match = re.search(r"^\s*-\s*\[\s*disabled\s*\]\s*Step\s*(\d)", line,
                          re.IGNORECASE)
        if match:
            idx = int(match.group(1))
            if 0 <= idx < len(STATES) - 1:
                disabled.add(STATES[idx])
    return disabled


def build_table(args, carried: dict, disabled: set = frozenset()) -> dict:
    """Compute the step table for this run. 'skipped'/'failed' markers carried
    from the previous status.md are terminal — they survive later updates,
    including '--state done' — EXCEPT when the new state explicitly targets
    the same step (a stepN state or failed:/skipped: of that step), which
    replaces the carried marker. Steps disabled in the config checklist are
    overridden to 'disabled' last (config wins over computed done/pending and
    carried markers), unless the current run explicitly targets that step."""
    table = {s: "pending" for s in STATES[:-1]}
    if args.state == "done":
        for s in STATES[:-1]:
            table[s] = "done"
        current_step = None
    else:
        if ":" in args.state:
            prefix, _, step = args.state.partition(":")
        else:
            prefix, step = "", args.state
        idx = STATES.index(step) if step in STATES else 0
        for s in STATES[:idx]:
            table[s] = "done"
        if step in table:
            table[step] = {"failed": "failed", "skipped": "skipped"}.get(prefix, "current")
        current_step = step if step in table else None
    for s, marker in carried.items():
        if s != current_step:
            table[s] = marker
    for s in disabled:
        if s != current_step:
            table[s] = "disabled"
    return table


def render_html(project_name: str, state: str, timestamp: str, detail: str,
                plan: str, table: dict, runlog_lines: list) -> str:
    """Render the self-contained dashboard.html page from the step table and
    the accumulated runlog lines. All user-supplied text is html.escape()d."""
    rows = []
    for s in STATES[:-1]:
        rows.append(f"<tr><td>{step_label(s)}</td><td>{ROW_SYMBOLS[table[s]]}</td></tr>\n")

    # group runlog lines by state, preserving order of first appearance
    groups = {}
    order = []
    for line in runlog_lines:
        parts = line.split(" | ", 2)
        if len(parts) < 2:
            continue
        ts, st = parts[0], parts[1]
        det = parts[2] if len(parts) == 3 else ""
        if st not in groups:
            groups[st] = []
            order.append(st)
        groups[st].append((ts, det))

    cards = []
    for st in order:
        entries = groups[st]
        label = step_label(st) if st in STATES[:-1] else html.escape(st)
        cards.append(f"<h3>{label}</h3>\n")
        shown = entries
        if st in REPEATABLE_STEPS and len(entries) > 1:
            # earlier repeats collapsed, only the last loop expanded
            for ts, det in entries[:-1]:
                cards.append(f"<details><summary>{html.escape(ts)}</summary>"
                             f"<p>{html.escape(det) or '(none)'}</p></details>\n")
            shown = entries[-1:]
        for ts, det in shown:
            cards.append(f"<p>{html.escape(ts)} — {html.escape(det) or '(none)'}</p>\n")

    log_rows = []
    for line in runlog_lines:
        parts = line.split(" | ", 2)
        if len(parts) < 2:
            continue
        ts, st = parts[0], parts[1]
        det = parts[2] if len(parts) == 3 else ""
        log_rows.append(f"<tr><td>{html.escape(ts)}</td><td>{html.escape(st)}</td>"
                        f"<td>{html.escape(det)}</td></tr>\n")

    return HTML_TEMPLATE.format(
        project_name=html.escape(project_name),
        state=html.escape(state),
        timestamp=html.escape(timestamp),
        detail=html.escape(detail),
        plan=html.escape(plan),
        rows="".join(rows),
        cards="".join(cards),
        log_rows="".join(log_rows),
    )


def write_html(dashboard: Path, page: str) -> Path:
    """Write dashboard.html into the dashboard directory; returns its path."""
    path = dashboard / "dashboard.html"
    path.write_text(page, encoding="utf-8")
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description="Update the DFMAX dashboard.")
    parser.add_argument("--root", default=".", help="project root directory")
    parser.add_argument("--state", required=True, help="new pipeline state")
    parser.add_argument("--detail", default="", help="one-line detail for the log")
    parser.add_argument("--plan", default="(none)", help="path of the plan document")
    parser.add_argument("--publish", default=None,
                        help="optional target folder; after generation the dashboard files "
                             "(dashboard.html, status.md, runlog.md) are copied there so a "
                             "browser can follow them from a served location, e.g. an HAOS "
                             "www folder (/config/www/dfmax)")
    args = parser.parse_args()

    root = Path(args.root)
    if not root.is_dir():
        print(f"error: root does not exist: {root}", file=sys.stderr)
        return 2

    if not valid_state(args.state):
        print(f"error: invalid state: {args.state}", file=sys.stderr)
        print("valid states: " + ", ".join(STATES)
              + ", failed:<any step state>, or skipped:<any step state>",
              file=sys.stderr)
        return 2

    dashboard = root / "dfmax" / "dashboard"
    try:
        dashboard.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        print(f"warning: could not create dashboard dir: {exc}", file=sys.stderr)
        return 2

    status_path = dashboard / "status.md"
    disabled = disabled_steps_from_config(root / "dfmax" / "config.md")
    table = build_table(args, carried_markers(status_path), disabled)

    timestamp = datetime.now().isoformat(timespec="seconds")
    project_name = root.resolve().name
    detail = args.detail or "(none)"
    content = STATUS_TEMPLATE.format(
        project_name=project_name,
        state=args.state,
        timestamp=timestamp,
        detail=detail,
        plan=args.plan,
        **table,
    )
    # never crash on an unreadable status.md — overwrite regardless
    try:
        status_path.write_text(content, encoding="utf-8")
    except OSError as exc:
        print(f"warning: could not write status.md: {exc}", file=sys.stderr)

    runlog = dashboard / "runlog.md"
    try:
        with runlog.open("a", encoding="utf-8") as fh:
            fh.write(f"{timestamp} | {args.state} | {detail}\n")
    except OSError as exc:
        print(f"warning: could not append runlog.md: {exc}", file=sys.stderr)

    try:
        runlog_lines = runlog.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        runlog_lines = []
    try:
        write_html(dashboard, render_html(project_name, args.state, timestamp,
                                          detail, args.plan, table, runlog_lines))
    except OSError as exc:
        print(f"warning: could not write dashboard.html: {exc}", file=sys.stderr)
        return 2

    if args.publish:
        target = Path(args.publish)
        try:
            target.mkdir(parents=True, exist_ok=True)
            for name in ("dashboard.html", "status.md", "runlog.md"):
                shutil.copy2(dashboard / name, target / name)
            print(f"published: {target.resolve()}")
        except OSError as exc:
            print(f"warning: could not publish to {target}: {exc}", file=sys.stderr)
            return 2

    return 0


if __name__ == "__main__":
    sys.exit(main())
