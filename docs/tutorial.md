# DFMAX — Step-by-step guide

A worked walkthrough of a DFMAX run, for the person driving it. The per-step deep
reference lives in `skills/dfmax/references/steps.md`; the conceptual manual
(folder map, state semantics) is `MANUAL.md`. This guide shows the run the way
you actually experience it: what DFMAX asks, what you type, what lands where.

## Where things live (the one rule)

Two zones, never mixed:

- `dfmax/` — framework state only. DFMAX writes and owns it; you read it.
  - `dfmax/config.md` — the project configuration (created at Step 0).
  - `dfmax/work/` — private intermediates (`last-coder-report.md`,
    `branch-base.txt`). Gitignored.
  - `dfmax/dashboard/` — `status.md` (live state), `runlog.md` (history),
    `dashboard.html` (the browser view).
- Your docs folder (set at Step 0 under folder conventions, default `docs/`) —
  all project documents: `design.md`, `requirements.md`, `test-report-<date>.md`,
  `manual.md`, `artifacts.md` — plus your project's own docs.

In the commands below, `<docs_folder>` stands for that folder (default `docs/`)
and `<skill_root>` for the skill location (for a folder-copy install that is
`<project>/.agents/skills/dfmax`; the resolved absolute path is recorded in
`dfmax/config.md` at Step 0 — and re-resolved automatically on resume, so a
moved or cloned project keeps working).

## Invoking the framework

Invoke the skill (`/skill:dfmax` on Pi) or just describe your project — the
skill auto-triggers. First run starts at Step 0; if `dfmax/config.md` already
exists, the flow resumes from `dfmax/dashboard/status.md`.

## Step 0 — Bootstrap/config

**What happens.** DFMAX first asks one question before any config prompt:

> "Do you have an input file or folder describing the project (spec, README,
> notes, requirements draft)? Give me a path, or press on with questions."

Give it a path and it does the reading for you: plain text files
(`*.md`/`*.txt`/`*.rst`; binaries ignored, ~1 MB per-file cap) are parsed, the
config is drafted, and you are asked **only the prompts the draft left blank**.
A good input file can shrink Step 0 to one or two questions. With no input
material, you answer the prompts one at a time: name, one-paragraph goal,
context/constraints, languages/tooling, folder conventions, dashboard path,
exclusions.

DFMAX then writes `dfmax/config.md`, creates `dfmax/work/` and
`dfmax/dashboard/`, updates the dashboard, and shows you the config to
confirm. The source file(s), if any, are recorded in the config's
`## Input material` section — later steps (and the tester) can trace claims
back to them.

```console
> /skill:dfmax
Do you have an input file or folder describing the project?
> docs/requirements-draft.md
[parsed] 4 of 6 config fields extracted; 2 questions follow:
  Folder conventions — where should documents live? (default: docs/)
  Anything to exclude?
```

## Step 1 — Brainstorm *(optional)*

**What happens.** With you, DFMAX restates the problem, lists candidate
approaches with honest trade-offs, picks one, and records the choice **and why**
in `<docs_folder>/design.md`. You make the decision; DFMAX writes it down.

**A take-or-skip moment.** After the recap DFMAX says "step 1 is optional — take
it or skip it?" Skipping is legitimate when your input material already fixes
the approach; the skip is recorded on the dashboard (`⊘ skipped`) and the run
moves to Step 2. This is how every optional step (1, 3, 7) presents itself.

**Optional enhancer.** At the end of this step DFMAX asks "Grill this draft?
(grill-me / no)". "grill-me" runs a relentless interview that stress-tests the
design before you commit to it; "no" moves straight on.

## Step 2 — Requirements

**What happens.** From `design.md`, DFMAX derives numbered, individually
testable requirements — one behavior per statement, IDs `R1, R2…`, priority
`must`/`should`, acceptance-test sketch written *now* — into
`<docs_folder>/requirements.md`. This file is the contract: the coder implements
R-ids, the tester verdicts R-ids. You sanity-check the list before moving on.

**Optional enhancer.** "Grill the requirements? (grill-me / no)" closes this
step as well.

## Step 3 — Branch *(optional)*

**What happens.** DFMAX creates and checks out `dfmax/<feature-name>` (name
derived from the goal, confirmed with you) and records the branch base commit
in `dfmax/work/branch-base.txt` — Step 8 needs it to detect whether `main`
moved. Skip it to work directly on your current branch; the Step 8
merge/alignment phase is then skipped too.

## Step 4 — Code (sub-agent)

**What happens.** DFMAX dispatches a coder sub-agent with a self-contained task:
config, requirements, design and context files by exact path. It writes code and
docs into your project and returns a summary + file list, recorded in
`dfmax/work/last-coder-report.md`. You supply context file paths; that's it.

**Optional enhancer.** After the coding step DFMAX asks "Optimize code?
(ponytail / no)" — a "lazy senior dev" pass that strips the code to the
smallest change that fully solves the task. Offered once per iteration.

## Step 5 — Test/review (sub-agent)

**What happens.** A read-only tester sub-agent verdicts every requirement with
evidence into `<docs_folder>/test-report-<date>.md`. It cannot edit code, so its
findings are untainted by authorship. You read the verdict.

## Step 6 — Iterate

**What happens.** `PASS` → next step. `FAIL` → back to Step 4 with the tester's
corrections appended verbatim, then Step 5 again. Maximum 3 iterations; on the
third failure DFMAX stops and hands you the report. Every iteration event is
logged on the dashboard with its iteration number as it happens — if you are
watching the browser dashboard, you see the loop turn in real time.

## Step 7 — Document *(optional)*

**What happens.** DFMAX writes `<docs_folder>/manual.md` (install/run/use) and
`<docs_folder>/artifacts.md` (what was produced, where, in/out data formats),
sourced from the project documents and the shipped code. You review the manual.
Skip it for prototypes.

## Step 8 — Commit/push

**What happens.** DFMAX reviews the full diff with you, commits on the feature
branch, and merges/pushes per your preference — never pushing without explicit
instruction. It then **verifies the commit**: `git status --short` must be
empty (including untracked files) and the intended files must actually be
tracked. When Step 3 created a branch and `main` moved since the branch
point, DFMAX runs the pre-merge alignment protocol first (merge `main` into the
branch, full-suite + tester integration review on the aligned branch, merge to
`main` only on green) — see `skills/dfmax/references/steps.md`, Step 8.

```console
> git add <changed files>
> git commit -m "feat(scope): message in the repo's existing style"
> git push origin <branch>        # only on your explicit instruction
> python <skill_root>/scripts/update_dashboard.py --root . --state step8-commit --detail "committed"
> python <skill_root>/scripts/update_dashboard.py --root . --state done --detail "pipeline complete"
```

## Watch it run in the browser

After any step, open `dfmax/dashboard/dashboard.html` — a self-contained HTML
file, no server needed (`start dfmax\dashboard\dashboard.html` on Windows). It
refreshes itself every ~10 seconds and shows the state banner, the step table
(✓ done / ⊘ skipped / → current / · pending / ✗ failed), a detail card per step,
and the runlog. You rarely need it: the agent prints a TUI recap of the same
table after every update, then announces the next step.

**Watching from another machine** (e.g. agent on a headless server, browser on
your PC): set the dashboard's publish target in the config (Dashboard section
at Step 0). Every update then copies `dashboard.html` to a served folder — on
Home Assistant OS that is `/config/www/dfmax/`, viewable at
`http://<server>:8123/local/dfmax/dashboard.html`.

## Failure handling (any step)

1. DFMAX records it on the dashboard:
   ```
   python <skill_root>/scripts/update_dashboard.py --root . --state failed:<step-state> --detail "<what failed>"
   ```
2. It reports the concrete error to you.
3. It stops. The failed state in `dashboard/status.md` is the resume anchor.

Do not retry a failed step more than once without new information — a second
identical failure is a design or environment problem; escalate.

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

Reading the dashboard state directly:

- `dfmax/dashboard/status.md` — live state: current step, last detail, timestamp,
  step table.
- `dfmax/dashboard/runlog.md` — append-only history: one line per update
  (`<ISO timestamp> | <state> | <detail>`); the audit trail of the whole run.

## Installing / porting the package

Full instructions: `INSTALL.md`. Short version:

**Option A — installer script (any agent):** clone the repo and run
`python install.py` — it detects your agent, copies the skills, and on Pi also
checks `pi-subagents`.

**Option B — Pi package:** `pi install git:github.com/mcasoni/dfmax`.

**Option C — manual folder copy:** copy `skills/dfmax/` into either

- `~/.pi/agent/skills/dfmax/` (Pi, user-level — available in every project), or
- `<project>/.agents/skills/dfmax/` (project-level, travels with the repo).

**Home Assistant OS / remote servers:** all options work the same way — the
skill has no runtime dependencies beyond the agent, git, and Python 3
(everything else is Markdown and stdlib Python). On a HAOS host, prefer a
user-level install so the skill survives container restarts; copy project
state (`dfmax/`) along if you want the new machine to resume an in-flight
project; set the dashboard publish target (Dashboard section at Step 0) to
watch the run from another machine.

**Usage after install:** `/skill:dfmax` (Pi) or describe your project and the
agent auto-triggers the skill. First run starts at step 0's config prompts; if
`dfmax/config.md` already exists, the flow resumes from
`dfmax/dashboard/status.md`.
