# DFMAX — User guide

Manual for the person driving a project with DFMAX. You talk to your AI coding agent
(Pi, Claude Code, Codex, …); DFMAX does
the bookkeeping. Nothing here requires editing the skill itself. The per-step deep
reference lives in `steps.md`; this guide teaches the flow.

## What DFMAX is

A coding-agent skill that walks any software project from concept to a debugged, documented, pushed
app through steps 0–8. Coding and testing run on sub-agents; a dashboard tracks where you
are; all framework state lives under `<project>/dfmax/`. DFMAX assumes only a coding agent + git +
Python 3 — everything else is your project's own tooling.

## Folder map — who owns what

DFMAX is strict about folder ownership: framework state and project documents never mix.

| Folder | Who creates it | What belongs there |
|--------|----------------|--------------------|
| `dfmax/config.md` | DFMAX at Step 0 (or you, hand-written) | The project configuration: name, goal, constraints, languages/tooling, folder conventions, step checklist, skill root. |
| `dfmax/dashboard/` | The dashboard script | `status.md` (live state), `runlog.md` (append-only history), `dashboard.html` (the browser view). Nothing else. |
| `dfmax/work/` | DFMAX during steps | Private intermediates: `last-coder-report.md`, `branch-base.txt`. Gitignored — never commit it, never reference it in deliverables. |
| `<docs_folder>/` (default `docs/`) | You choose it in the config; DFMAX writes documents there | Project documents: `design.md`, `requirements.md`, `test-report-*.md`, `manual.md`, `artifacts.md` — plus your project's own docs. |
| Your code/tests folders | You and your tooling | The project itself. DFMAX's coder sub-agent writes here, the tester reads here. |

`<docs_folder>` is whatever you set under "Folder conventions" in the config (prompt 5),
defaulting to `docs/`. In the examples below it is written as `<docs_folder>`; substitute
your project's value.

## Invoking it

- Invoke the skill by name (`/skill:dfmax` on Pi) or just ask for a "guided DFMAX
  project" — the skill description
  triggers it automatically when you start or continue a guided project.
- DFMAX checks `<project>/dfmax/config.md` first: missing → it starts at Step 0 (config);
  present → it reads `dfmax/dashboard/status.md` and resumes at the recorded step.

## Step 0 — Bootstrap, walked through

Step 0 configures the project and creates the framework state. It opens with one question
before any config prompts:

> "Do you have an input file or folder describing the project (spec, README, notes,
> requirements draft)? Give me a path, or press on with questions."

**If you give a path** (a file, or a folder of `*.md`/`*.txt`/`*.rst` files — binary files
are ignored, and files over ~1 MB are skipped): DFMAX reads it, extracts whatever maps to
the config fields, drafts `config.md` from the template, shows you the draft, and then
asks **only the prompts the draft left blank**. A good spec file can take this from six
questions down to one or two. What was read and what was extracted from it is recorded in
the config's `## Input material` section, so later steps (and the tester) can go back to
the source.

**If you have nothing yet**, you answer the prompts one at a time:

1. Project name
2. One-paragraph goal — what the project does
3. Context & constraints — platform, OS, existing code, hard limits
4. Primary language(s) and tooling — test framework, build commands
5. Folder conventions — or accept the defaults (this is where `<docs_folder>` is set)
6. Dashboard file path — mandatory with a default: DFMAX proposes
   `<project>/dfmax/dashboard/dashboard.html`; confirm or change it. Optionally also a
   *publish target* — a folder the dashboard files get copied to on every update
   (`update_dashboard.py --publish`, e.g. an HAOS www folder `/config/www/dfmax`), so a
   browser on another machine can follow the run live.
7. Anything to exclude

Then DFMAX writes `dfmax/config.md`, creates `dfmax/work/` and `dfmax/dashboard/`,
updates the dashboard, and shows you the config to confirm. **When you confirm**, DFMAX
immediately records the next step as current on the dashboard (`step1-brainstorm`, or
the first non-skipped step after it), so resuming later never loops back to the config
gate. You can hand-edit `config.md` any time — later steps read it fresh.

## The steps, one paragraph each

After **every** step DFMAX updates the dashboard and prints a recap of the step table
(✓ done, ⊘ skipped, ⊘ disabled, → current, · pending, ✗ failed), then announces what
comes next.

**Step 1 — Brainstorm** *(optional)*. With you, DFMAX restates the problem, lists
candidate approaches with honest trade-offs, and records the chosen approach **and why**
in `<docs_folder>/design.md`. You decide the approach; DFMAX writes it down. Skip it when
your input material already fixes the approach — DFMAX asks "Take step 1 or skip it?"
after the recap, and a skip is recorded on the dashboard as `skipped:step1-brainstorm`.
Before the dashboard update DFMAX asks **"Grill this draft? (grill-me / no)"** — a "yes"
runs the grill-me interview on the draft and folds the answers in (see *Installing the
optional skills*).

```
python <skill_root>/scripts/update_dashboard.py --root . --state step1-brainstorm --detail "design decided"
```

**Step 2 — Requirements** *(mandatory)*. From the design, DFMAX derives numbered,
individually testable requirements (`R1, R2…`, priority `must`/`should`, each with an
acceptance-test sketch) into `<docs_folder>/requirements.md`. You sanity-check the list
and confirm priorities; this file is the contract both sub-agents work from. DFMAX then
asks **"Grill the requirements? (grill-me / no)"** before the dashboard update.

**Step 3 — Branch** *(optional)*. DFMAX creates and checks out the git branch
`dfmax/<feature>` and records the branch's base commit SHA in
`dfmax/work/branch-base.txt` — Step 8 needs it to detect whether `main` moved. You
approve the branch name. Skip it when you want to work directly on your current branch
(common for tiny projects); the Step 8 merge phase is then skipped too.

```
git rev-parse HEAD > dfmax/work/branch-base.txt
python <skill_root>/scripts/update_dashboard.py --root . --state step3-branch --detail "branch created"
```

**Step 4 — Code** *(mandatory, sub-agent)*. DFMAX dispatches a coder sub-agent with a
fully self-contained task (config path, requirements path, design path, context files —
exact paths, never conversation context). The sub-agent writes code and docs into the
project and returns a summary + file list, recorded in `dfmax/work/last-coder-report.md`.
You provide context file paths; DFMAX does the dispatch and bookkeeping. Before testing,
DFMAX asks **"Optimize code? (ponytail / no)"** — a "yes" runs an optimization pass over
the new code only ("keep just what the task needs"), with your project constraints from
the config applied so it cannot sneak in excluded dependencies.

**Step 5 — Test** *(mandatory, sub-agent)*. DFMAX dispatches a read-only tester sub-agent
that verdicts every requirement with evidence into
`<docs_folder>/test-report-<date>.md` (per-requirement pass/fail + suggested
corrections). It cannot edit code, so its findings are untainted by authorship. You do
nothing; you read the verdict.

**Step 6 — Iterate** *(mandatory, bounded)*. `PASS` → move on. `FAIL` → back to Step 4
with the tester's corrections appended verbatim to the coder task, then Step 5 again.
Maximum 3 iterations; on the third failure DFMAX stops and escalates to you with the
report. You decide what to change when escalation happens. Every iteration leaves its
own line in the dashboard runlog (`iteration k/3: <verdict>`), so the full loop is
visible — in the runlog table and via grep — even though the HTML detail card collapses
repeated runs to keep the page readable.

**Step 7 — Document** *(optional)*. DFMAX writes `<docs_folder>/manual.md` (install/run/
use), `<docs_folder>/artifacts.md` (what was produced, where, in/out data formats). You
review the manual. Skip it for throwaway/prototype work.

**Step 8 — Commit/push** *(mandatory)*. DFMAX reviews the full diff with you, commits on
the feature branch, and merges/pushes per your preference — never pushing without your
explicit instruction. When the project was branched and `main` moved since the branch
point, DFMAX runs the pre-merge alignment protocol first (see `steps.md`, Step 8): merge
`main` into the branch, run the whole test suite plus a tester integration review on the
aligned branch, and merge into `main` only once everything is green. You approve every
commit. Before DFMAX declares the step done it *verifies* the commit: `git status
--short` must be empty and the tracked files must match the coder's reported file list
(`git ls-files`) — a glance at the status output can miss untracked deliverables, which
is exactly how a run once shipped a dashboard while the application source sat
untracked.

```
python <skill_root>/scripts/update_dashboard.py --root . --state step8-commit --detail "committed"
python <skill_root>/scripts/update_dashboard.py --root . --state done --detail "pipeline complete"
```

## Resuming an interrupted session

Nothing special required — that is the point. Re-invoke the skill (`/skill:dfmax`, or
just say "continue the DFMAX project") in the same project:

1. DFMAX reads `dfmax/config.md` — its presence says the project is configured.
2. It reads `dfmax/dashboard/status.md` — the recorded state is the resume point. If the
   step checklist in `config.md` and the dashboard disagree, **`status.md` wins**: the
   dashboard is the live state.
3. It re-resolves the skill root (repo-local `.agents/skills/dfmax` or the installed
   skill location) instead of blindly trusting the config's `## Skill root` — that value
   is per-machine and goes stale after a move, clone or reinstall. If it changed, DFMAX
   updates the config; if it cannot be resolved, it asks you.
4. It continues from there. Artifacts from earlier steps (`design.md`,
   `requirements.md`, the last test report) are already on disk in `<docs_folder>/`.

State markers you may see and what they mean:

- `failed:<step>` — the last run stopped at that step. Read the failure detail on the
  dashboard, fix the cause, and re-invoke the skill. Re-running the step and reaching its
  next state clears the failed marker — a marker only changes when a new explicit state
  says so.
- `skipped:<step>` — an optional step you skipped at the take-or-skip prompt. It stays
  skipped for the rest of the run; a later "everything before current is done" update
  never overwrites it with `done`.
- `⊘ disabled` — steps marked `[disabled]` in the config checklist (e.g. Steps 3/8 for
  a non-versioned project). They show as disabled from the very first dashboard update
  and are never marked done, even at `--state done`.
- Skipped and failed markers are terminal: they survive subsequent dashboard updates,
  including `--state done`. Only a new explicit state for that step changes them
  (a disabled step is recomputed from the config on every run, so un-disabling it in
  `dfmax/config.md` makes the dashboard show it normally again).

## Reading the dashboard

Open `dfmax/dashboard/dashboard.html` in a browser (`start dfmax\dashboard\dashboard.html`
on Windows; it is a plain self-contained HTML file with inline styles and a ~10-second
auto-refresh, so it also works over remote/HAOS file shares). You see the current state
banner, the step table (✓ done / ⊘ skipped / → current / ✗ failed / · pending), a detail
card per step built from the runlog, and the full runlog table at the bottom.

You rarely need to open it by hand: after **every** dashboard update the agent prints a
TUI recap of the same table, then announces the next step — and asks "Take step N or skip
it?" only when that step is optional. Mandatory steps just get announced.

The backing files, if you want the raw data:

- `dfmax/dashboard/status.md` — live state: current step, last detail, timestamp, step table.
- `dfmax/dashboard/runlog.md` — append-only history: one line per update
  (`<ISO timestamp> | <state> | <detail>`). The audit trail of the whole run.

If the dashboard ever looks wrong, regenerate it:
`python <skill_root>/scripts/update_dashboard.py --root . --state <STATE> [--plan "<path>"]`
(the resolved skill root is recorded in `dfmax/config.md` at Step 0; repo-local that is
`python .agents/skills/dfmax/scripts/update_dashboard.py …`).

**Do not hand-edit the dashboard files.** `status.md`, `runlog.md` and `dashboard.html`
are written by the script, in one coherent run — hand edits leave the HTML stale (the
browser view frozen at an old step while `status.md` moved on). If something looks
wrong, re-run the script for the current state; never patch the files directly.

**Watching from another machine:** set a publish target in the config's Dashboard
section, then every update with `--publish <folder>` copies `dashboard.html`,
`status.md` and `runlog.md` to that folder — e.g. HAOS `/config/www/dfmax`, viewed at
`http://<host>:8123/local/dfmax/dashboard.html`. The page carries a ~10-second
auto-refresh meta tag, so a browser left open follows the run.

## Installing the optional skills

Two optional enhancers are offered at fixed points (end of Steps 1 and 2, end of
Step 4). DFMAX never triggers them on its own — it only asks, and "no" moves on.
Both ship **embedded with the dfmax package** (vendored from their upstream sources
under their MIT licenses — see `THIRD-PARTY-NOTICES.md` in the dfmax repo):

- **grill-me** — a relentless interview that sharpens a draft before you commit to it
  (vendored from github.com/mattpocock/skills).
- **ponytail** — an optimization pass that keeps only the code the task needs
  (vendored from github.com/DietrichGebert/ponytail).

If you answer "yes" at one of the prompts and the skill is missing, DFMAX tells you and
continues without it — the pipeline never blocks on an optional skill.

## What to expect from DFMAX replies

After every reply — in every step, every iteration, even when the pipeline is idle —
DFMAX ends with the **guidance table**:

```
| DFMAX phase | Just completed | Next phase | Expected from your prompt |
```

The recap table (✓/⊘/→/·/✗) narrates progress; the guidance table orients the next
interaction — it names the phase you are in, what just happened, what comes next, and
exactly what to type. If a reply ever lacks it, ask for it; it is permanent DFMAX
behavior.

## Exporting the skill to another machine

Two ways:

1. **Installer** (recommended): clone the repo and run `python install.py` — it detects
   your agent, installs the skill, and on Pi also checks `pi-subagents`. See
   `INSTALL.md` for every agent and option.
2. **Pi package**: `pi install git:github.com/mcasoni/dfmax`.
3. **Folder copy**: copy the whole `skills/dfmax/` folder into the target project's
   `.agents/skills/dfmax/` or into the agent's global skills folder (Pi:
   `~/.pi/agent/skills/`; standard Agent-Skills location: `~/.agents/skills/`).

DFMAX itself needs only a coding agent + git + Python 3. Your project brings its own tooling.
Project state (`dfmax/`) is per-project — copy it along if you want the new machine to
resume an in-flight project.
