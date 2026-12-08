# DFMAX — Design Framework of MAX

**DFMAX is a skill for AI coding agents (Pi, Claude Code, Codex, …) that walks
any software project from a rough idea to a debugged, documented, pushed app —
one guided step at a time, with you making every decision and the agent doing
the bookkeeping.**

Think of it as a checklist-wielding project lead that lives inside your coding
agent: it interviews you at the start, writes the design and requirements
documents you approve, dispatches a coder and an independent tester, keeps
score in a dashboard you can watch in a browser, and never pushes anything to
git without your explicit instruction.

## The pipeline at a glance

| # | Step | What happens | Optional? |
|---|------|--------------|-----------|
| 0 | Bootstrap | Interviews you (or reads your spec file) and writes `dfmax/config.md` | no |
| 1 | Brainstorm | Restates the problem, compares approaches, records the design decision **and why** | yes |
| 2 | Requirements | Derives numbered, testable requirements (`R1, R2, …`) — the contract for coding and testing | no |
| 3 | Branch | Creates a git branch `dfmax/<feature>` | yes |
| 4 | Code | Dispatches a coder sub-agent with a self-contained task | no |
| 5 | Test | Dispatches a **read-only** tester that verdicts every requirement with evidence | no |
| 6 | Iterate | FAIL → back to Step 4 with the tester's corrections (max 3 rounds) | loop |
| 7 | Document | Writes a user manual + artifact list for the project | yes |
| 8 | Commit/push | Reviews the diff with you, commits, pushes (only on your say-so) | no |

Everything is **resumable**: state lives in `dfmax/dashboard/status.md` inside
your project. Interrupted? Re-invoke the skill — it picks up exactly where it
stopped.

## Quick start

```console
# 1. Install (see INSTALL.md for Claude Code / Codex / manual options)
git clone https://github.com/mcasoni/dfmax
cd dfmax
python install.py

# 2. On Pi only: make sure the sub-agent extension is there
pi install npm:pi-subagents      # skip if already installed

# 3. In your project folder, tell your agent:
#      "guided DFMAX project"
#    … and answer the questions. That's it.
```

While DFMAX runs you can open `dfmax/dashboard/dashboard.html` in a browser —
a self-contained page (no server) that refreshes itself and shows every step,
state, and log line.

## What's in the box

```
skills/dfmax/       the DFMAX skill itself (SKILL.md, references, templates, dashboard script)
skills/grill-me/    optional interview skill, offered at the end of Steps 1 and 2
skills/grilling/    the interview engine grill-me delegates to (both vendored)
skills/ponytail/    optional "lazy senior dev" optimization pass, offered at the end of Step 4
install.py          installer + environment checker (python install.py --check)
tests/              unit tests for the dashboard script
docs/               design doc, step-by-step tutorial, improvements backlog
```

The three optional skills are **explicit-request-only**: DFMAX asks
("Grill this draft? (grill-me / no)", "Optimize code? (ponytail / no)") and a
"no" simply moves on. They never fire on their own, and ordinary prompts
outside DFMAX are never affected. They are vendored from their upstream
projects under MIT licenses — see `THIRD-PARTY-NOTICES.md`.

## Requirements

- Any Agent-Skills-compatible coding agent. On **Pi**, install the
  `pi-subagents` extension for the sub-agent steps (`pi install npm:pi-subagents`);
  Claude Code uses its built-in subagents; if an agent has no sub-agent tool,
  DFMAX offers to run those steps in-session instead.
- git, and Python 3.8+ (standard library only — no pip installs).
- Your project brings its own tooling; DFMAX assumes nothing else.

## Documentation

- **INSTALL.md** — installation for every agent, for dummies.
- **MANUAL.md** — the full user manual: folder map, every step, the dashboard,
  resuming, failure handling.
- **docs/tutorial.md** — a worked step-by-step walkthrough of a real run.
- **docs/design.md** — the design doc (what DFMAX is and why it is built this way).
- **docs/improvements-backlog.md** — the validation-driven improvement log (all items applied).

## License

MIT © 2026 Massimo Casoni — see `LICENSE`. Embedded third-party skills
(grill-me, grilling, ponytail) remain MIT © their authors; their license texts
ship inside their folders and in `THIRD-PARTY-NOTICES.md`.
