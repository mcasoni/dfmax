# DFMAX — User Manual

Manual for the person driving a project with DFMAX. You talk to your AI coding
agent (Pi, Claude Code, Codex, …); DFMAX does the bookkeeping. Nothing here
requires editing the skill itself. Installation is covered in `INSTALL.md`;
a worked walkthrough is in `docs/tutorial.md`; the per-step deep reference
lives in `skills/dfmax/references/steps.md`. This manual teaches the flow.

## What DFMAX is

A coding-agent skill that walks any software project from concept to a
debugged, documented, pushed app through steps 0–8. Coding and testing run on
sub-agents (or in-session, if your agent has no sub-agent tool); a dashboard
tracks where you are; all framework state lives under `<project>/dfmax/`.
DFMAX assumes only a coding agent + git + Python 3 — everything else is your
project's own tooling.

You stay in control at every step: DFMAX proposes, you decide. It never
pushes to git without your explicit instruction, and every artifact (design,
requirements, test report) is a Markdown file you can read and correct.

## Folder map — who owns what

DFMAX is strict about folder ownership: framework state and project documents
never mix.

| Folder | Who creates it | What belongs there |
|--------|----------------|--------------------|
| `dfmax/config.md` | DFMAX at Step 0 (or you, hand-written) | The project configuration: name, goal, constraints, languages/tooling, folder conventions, step checklist, skill root, dashboard path. |
| `dfmax/dashboard/` | The dashboard script | `status.md` (live state), `runlog.md` (append-only history), `dashboard.html` (the browser view). Nothing else. |
| `dfmax/work/` | DFMAX during steps | Private intermediates: `last-coder-report.md`, `branch-base.txt`. Gitignored — never commit it, never reference it in deliverables. |
| `<docs_folder>/` (default `docs/`) | You choose it in the config; DFMAX writes documents there | Project documents: `design.md`, `requirements.md`, `test-report-*.md`, `manual.md`, `artifacts.md` — plus your project's own docs. |
| Your code/tests folders | You and your tooling | The project itself. DFMAX's coder sub-agent writes here, the tester reads here. |

`<docs_folder>` is whatever you set under "Folder conventions" in the config
(prompt 5), defaulting to `docs/`. In the examples below it is written as
`<docs_folder>`; substitute your project's value.

## Invoking it

Invoke the skill by name (`/skill:dfmax` on Pi) or just ask for a "guided
DFMAX project" — the skill description triggers it automatically when you
start or continue a guided project.

- DFMAX checks `<project>/dfmax/config.md` first: missing → it starts at
  Step 0 (config); present → it reads `dfmax/dashboard/status.md` and resumes
  at the recorded step.
- You can run it inside any folder that is a git repository (or is about to
  become one).

## The steps, one by one

### Step 0 — Bootstrap/config

DFMAX first asks: "Do you have an input file or folder describing the project
(spec, README, notes, requirements draft)? Give me a path, or press on with
questions." Give it a path and it reads the material for you — a good input
file can shrink Step 0 to one or two questions. Then it asks, one at a time:
project name, one-paragraph goal, context/constraints, languages/tooling,
folder conventions (where documents live), exclusions, and where the dashboard
should live. It writes `dfmax/config.md`, creates `dfmax/work/` and
`dfmax/dashboard/`, and shows you the config to confirm. Nothing proceeds
until you confirm.

### Step 1 — Brainstorm *(optional)*

DFMAX restates the problem, lists candidate approaches with honest trade-offs,
picks one with you, and records the choice **and why** in
`<docs_folder>/design.md`. At the end it asks "Grill this draft? (grill-me /
no)" — answering "grill-me" runs a relentless interview that stress-tests the
design before you commit to it. Skipping Step 1 entirely is legitimate (say
so when offered) and is recorded on the dashboard.

### Step 2 — Requirements

From `design.md`, DFMAX derives numbered, individually testable requirements —
one behavior per statement, IDs `R1, R2…`, priority `must`/`should`, and an
acceptance-test sketch written *now* — into `<docs_folder>/requirements.md`.
This file is the contract: the coder implements R-ids, the tester verdicts
R-ids. You sanity-check the list before moving on. A "Grill the requirements?
(grill-me / no)" offer closes this step too.

### Step 3 — Branch *(optional)*

DFMAX creates and checks out `dfmax/<feature-name>` (name derived from the
goal, confirmed with you) and records the branch base commit in
`dfmax/work/branch-base.txt` — Step 8 needs it to detect whether `main`
moved. Skip it to work directly on your current branch; the Step 8
merge/alignment phase is then skipped too.

### Step 4 — Code (sub-agent)

DFMAX dispatches a coder sub-agent with a fully self-contained task text
(config, requirements, design and context files by exact path — the sub-agent
sees none of your conversation). It writes code and docs into your project
and returns a summary + file list. You supply context file paths; that's it.
Afterwards DFMAX asks "Optimize code? (ponytail / no)" — "ponytail" runs a
"lazy senior dev" pass that strips the code to the smallest change that fully
solves the task. If your agent has no sub-agent tool, DFMAX tells you and
offers to install one (Pi) or run the step in-session; the run never blocks.

### Step 5 — Test/review (sub-agent)

A **read-only** tester sub-agent verdicts every requirement with evidence into
`<docs_folder>/test-report-<date>.md`. It cannot edit code, so its findings
are untainted by authorship. You read the verdict: PASS or FAIL per R-id.

### Step 6 — Iterate

PASS → next step. FAIL → back to Step 4 with the tester's corrections appended
verbatim, then Step 5 again. Maximum 3 iterations; on the third failure DFMAX
stops and hands you the report. Every iteration event is logged on the
dashboard with its iteration number as it happens.

### Step 7 — Document *(optional)*

DFMAX writes `<docs_folder>/manual.md` (install/run/use) and
`<docs_folder>/artifacts.md` (what was produced, where, in/out data formats),
sourced from the project documents and the shipped code. You review the
manual. Skip it for prototypes.

### Step 8 — Commit/push

DFMAX reviews the full diff with you, commits on the feature branch, and
merges/pushes per your preference — **never pushing without explicit
instruction**. It then verifies the commit: `git status --short` must be
empty (including untracked files) and the intended files must actually be
tracked — no "clean" by eyeballing. When Step 3 created a branch and `main`
moved since the branch point, DFMAX runs the pre-merge alignment protocol
first (merge `main` into the branch, full suite + tester integration review
on the aligned branch, merge to `main` only on green).

## The dashboard

Open `dfmax/dashboard/dashboard.html` in a browser (double-click it; no
server needed). It refreshes itself every ~10 seconds and shows:

- a state banner (current step, last detail, timestamp),
- the step table: ✓ done, ⊘ skipped, ⊘ disabled, → current, · pending,
  ✗ failed,
- a detail card per step, and the runlog (append-only history).

Two companion files hold the same truth as Markdown: `status.md` (live
state) and `runlog.md` (history). The dashboard is regenerated by
`skills/dfmax/scripts/update_dashboard.py` at every step start, every
accepted/declined option, and every step end — that
script is the **only** sanctioned way to change dashboard state (hand-editing
status/runlog is forbidden; DFMAX will refuse and regenerate). Steps marked
`[disabled]` in the config checklist show as `⊘ disabled` from the very first
update and are never marked done — not even when the pipeline finishes.

Remote viewing: the config can record a `--publish` target folder (e.g. a
web-served directory on HAOS); every update then copies `dashboard.html`
there, so a browser on another machine follows the run at
`http://<host>:<port>/local/dfmax/dashboard.html`.

## What to expect from DFMAX replies

After every reply — in every step, every iteration, even when the pipeline is
idle — DFMAX ends with the **guidance table**:

```
| DFMAX phase | Just completed | Next phase | Expected from your prompt |
```

The recap table (✓/⊘/→/·/✗) narrates progress; the guidance table orients the
next interaction — it names the phase you are in, what just happened, what
comes next, and exactly what to type. If a reply ever lacks it, ask for it;
it is permanent DFMAX behavior.

## The optional enhancers (grill-me, ponytail)

Two optional skills ship with DFMAX and are offered at fixed points (end of
Steps 1 and 2, end of Step 4). DFMAX never triggers them on its own — it only
asks, and "no" moves on. Outside DFMAX they stay dormant: they do not fire on
ordinary prompts.

- **grill-me** — a relentless interview that sharpens a draft before you
  commit to it (an interviewer that asks numbered questions in rounds, with a
  recommended answer each, until nothing is left assumed).
- **ponytail** — an optimization pass that keeps only the code the task needs
  ("lazy senior dev" mode: smallest complete change, and a one-read summary).

Both are vendored from their upstream projects under MIT licenses — see
`THIRD-PARTY-NOTICES.md`. If you answer "yes" and the skill is missing, DFMAX
tells you and continues without it — the pipeline never blocks on an optional
skill.

## Failure handling (any step)

1. DFMAX records it on the dashboard (`failed:<step>`, with the detail).
2. It reports the concrete error to you.
3. It stops. The failed state in `dashboard/status.md` is the resume anchor.

Do not retry a failed step more than once without new information — a second
identical failure is a design or environment problem; escalate (read the
report, fix the environment, then resume).

## Resuming after an interruption

Nothing special required — that is the point. Re-invoke the skill in the same
project:

1. DFMAX reads `dfmax/config.md` (your project is configured).
2. It reads `dfmax/dashboard/status.md` — the recorded state (including
   `failed:<step>` and `skipped:<step>`) is the resume point. If the step
   checklist in `config.md` and the dashboard disagree, **`status.md` wins**.
3. It continues from there. Artifacts from earlier steps (`design.md`,
   `requirements.md`, the last test report) are already on disk in your docs
   folder.

Reading the state directly: `dfmax/dashboard/status.md` is the live state;
`dfmax/dashboard/runlog.md` is the audit trail of the whole run (one line per
event, `<ISO timestamp> | <state> | <detail>`).

## Updating / moving DFMAX

- Update a folder-copy install: re-run `python install.py` from an updated
  clone (it replaces the copied skills in place).
- Update a Pi package install: `pi update` (or re-run
  `pi install git:github.com/mcasoni/dfmax`).
- Notification: after a Pi package update, Pi shows the new CHANGELOG entries
  under "Extension Updates" at the next launch — the automatic "new revision"
  notice. (Folder-copy installs have no notification; re-run
  `python install.py` from an updated clone. An `--check-update` option is
  planned — see B10 in `docs/improvements-backlog.md`.)
- Move a project to another machine: copy the project folder; DFMAX
  re-resolves the skill root at the next resume (a stale recorded path is
  detected and fixed), and per-project state (`dfmax/`) travels with the
  project. Install DFMAX on the new machine first (see `INSTALL.md`).

## Troubleshooting

| Symptom | Likely cause / fix |
|---------|--------------------|
| "no sub-agent tool available" at Step 4 | Pi: `pi install npm:pi-subagents`. Other agents: choose the offered in-session mode. |
| Dashboard HTML not updating | Someone hand-edited state, or the script wasn't run; DFMAX regenerates from status.md — check the script's output for errors. |
| "Skill root not found" after moving a project | Resume once; DFMAX re-resolves and updates `config.md`. |
| Tester keeps failing the same R-id | Read `test-report-*.md`; if the requirement itself is wrong, fix `requirements.md` and re-run Step 5. |
| Step 8 says the commit is not clean | Untracked files exist; `git status --short` shows them — add or ignore them, then re-run the verification. |
