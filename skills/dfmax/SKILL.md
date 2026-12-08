---
name: dfmax
description: "Design Framework by MAX. Use when starting or continuing a guided software project: configures itself via prompts, then walks brainstorming, requirements, branching, sub-agent coding/testing, iteration, documentation, and commit/push with a live dashboard."
---

# DFMAX — Design Framework of MAX

Guided pipeline for any software project, tool-agnostic (Python, Android, web, embedded…).
All project state lives under `<project>/dfmax/` (config.md, work/, dashboard/) while
project documents go to the configured docs folder (default `docs/`) — see
`references/user-guide.md` for the folder map. Details for every step are in
`references/steps.md`; the end-user manual is `references/user-guide.md`.

## State check (always first)

1. Read `<project>/dfmax/config.md`.
   - If **missing** → go to **Step 0** (bootstrap).
   - If **present** → read `<project>/dfmax/dashboard/status.md` and resume at the recorded step.
   - If `config.md` exists but `dashboard/status.md` is missing or unreadable → run the
     dashboard script for the step implied by the config checklist, then resume.
   - If the step checklist in `config.md` and `dashboard/status.md` disagree, `status.md` wins.
   - At Step 0, record the resolved skill root in `dfmax/config.md` so resume logic can
     reconstruct it (needed to locate `scripts/update_dashboard.py` on later runs).
   - On every resume, **re-resolve the skill root** instead of blindly trusting the
     config's `## Skill root` (a per-machine value that goes stale after a move, clone
     or reinstall): check the repo-local `.agents/skills/dfmax` folder, then the
     installed skill location. If it differs from the config, update the config and
     continue; if it cannot be resolved, tell the user and ask for the path.
2. Never proceed past Step 1 without a config file. If the user asks to skip configuration,
   tell them to run Step 0 (or hand-write `dfmax/config.md` from the template) first.

Step 3 (branch), Step 1 (brainstorm), Step 7 (document) are optional; when the next step
is optional, ask the user take-or-skip after the recap.

## Dashboard update (at every step start, every decision, and every step end — never skip)

The dashboard must never lag behind the conversation. Three update moments, all via
the script (re-running the same state is fine — it appends to the runlog):

1. **Step start** — when you announce a new step, immediately run the script for that
   step's state with `--detail "started: <one line>"`, so the step shows as → current
   while it runs.
2. **Every decision** — when an option is accepted or declined (take-or-skip,
   grill-me, ponytail), record it right away on the current step's state
   (`--state <current-step-state> --detail "<decision>"`). A skip additionally records
   `skipped:<step-state>`.
3. **Step end** — success or failure, run the script with the result detail (as
   before).

Run:

```
python <skill_root>/scripts/update_dashboard.py --root . --state <STATE> [--detail "<one line>"] [--plan "<path>"]
```

`<skill_root>` is the resolved absolute path of the `dfmax` skill folder (repo-local it
is `.agents/skills/dfmax`; at Step 0 it is recorded in `dfmax/config.md` so later runs
can reconstruct it).

After every update, print the recap: each step with its symbol from
`dfmax/dashboard/status.md` — ✓ done, ⊘ skipped/disabled, → current, · pending,
✗ failed — then
announce the next step. If the next step is optional, ask "Take step N or skip it?";
if the user says skip, run `--state skipped:<step-state> --detail "<reason>"` and
continue to the following step. Mandatory steps just announce ("next: step 2 —
requirements, starting"). Steps marked `[disabled]` in the config checklist render as
`⊘ disabled` on every dashboard update — from the first one, before the step is ever
reached — and are never marked done (the script reads `dfmax/config.md` itself; no
extra call is needed).

After the recap, end every reply — every step, every iteration, even outside an active
pipeline — with the **guidance table** (four columns, one row):

```
| DFMAX phase | Just completed | Next phase | Expected from your prompt |
```

The table orients the next interaction: it states where the flow stands and exactly
what to type next. It complements the recap (the recap narrates progress, the table
orients the next prompt) and is permanent DFMAX behavior, not an optional extra.

`<STATE>` is one of `step0-config`, `step1-brainstorm`, `step2-requirements`, `step3-branch`,
`step4-coding`, `step5-testing`, `step6-iterating`, `step7-documenting`, `step8-commit`,
`done`, `failed:<any step state>`, or `skipped:<any step state>` (skipped optional steps,
see the recap protocol below). Run it with `--root <project_root>` when working
outside the project root. Add `--publish <folder>` (recorded in the config's Dashboard
section as the publish target) to copy the dashboard files to a served folder — e.g.
an HAOS `/config/www/dfmax` — on every update.

## Optional enhancers (explicit request only)

Two optional skills are offered at fixed points. **DFMAX never invokes them on its own
initiative**: it only *asks*, with the exact two-option prompts below, at exactly those
points — nowhere else. "No" is a complete answer: move on without comment.

- **grill-me** (mattpocock/skills) — a relentless interview that sharpens a draft.
  Offered twice: at the **end of Step 1** — "Grill this draft? (grill-me / no)" — and at
  the **end of Step 2** — "Grill the requirements? (grill-me / no)". If accepted, run
  the grill-me protocol: read the installed skill's `SKILL.md` and follow it (rounds of
  questions over the unsettled parts), fold every answer into `design.md` /
  `requirements.md`, and re-show the updated document. If the skill is not installed,
  say so, give the install line from `references/user-guide.md` ("Installing the
  optional skills"), and continue without it.
- **ponytail** (DietrichGebert/ponytail) — a "only the code the task needs"
  optimization pass. Offered once per iteration, at the **end of Step 4** before
  Step 5 — "Optimize code? (ponytail / no)". If accepted, run the ponytail pass: read
  the installed skill's `SKILL.md` and follow it over the code written in this
  iteration, passing the project's constraints from `config.md` (languages, tooling,
  exclusions) so it does not introduce excluded dependencies; update the file list in
  `dfmax/work/last-coder-report.md` if files changed. If the skill is not installed,
  say so, point at the install line, and continue without it.

Both skills are user-invoked by design (grill-me ships
`disable-model-invocation: true`): following their `SKILL.md` as instructions after the
user accepted the prompt is the sanctioned path — auto-triggering is not.

## Step 0 — Bootstrap/config

Input: an input file/folder (optional) plus answers from the user. Output: `<project>/dfmax/config.md`.

1. Ask FIRST:
   > "Do you have an input file or folder describing the project (spec, README, notes,
   > requirements draft)? Give me a path, or press on with questions."

   If a path is given: read it — plain text only (`*.md`/`*.txt`/`*.rst`; ignore binaries;
   ≤ ~1 MB per file). Extract what maps to config fields (name, goal, context/constraints,
   languages/tooling, folder conventions, exclusions), draft `config.md` from the
   template, show the draft, then ask **only the prompts left blank** (one at a time).
   If no path: continue with all prompts.
2. Ask these prompts **one at a time**, waiting for each answer (only the blanks when
   an input file was parsed):
   - Project name?
   - One-paragraph goal — what does this project do?
   - Context & constraints (platform, OS, existing code, hard deadlines)?
   - Primary language(s) and tooling (test framework, build system)?
   - Folder conventions (where code, docs, tests live — or accept defaults)?
   - Dashboard file path — mandatory prompt with a default: propose
     `<project>/dfmax/dashboard/dashboard.html` and let the user confirm or modify.
     Record it in the config's Dashboard section together with the optional publish
     target (a folder for `--publish`, e.g. an HAOS www folder; empty = nowhere).
   - Anything to exclude from the framework's scope?
3. Fill `templates/config-template.md` with the answers → write `<project>/dfmax/config.md`.
   In the config's `## Input material` section, record the source path(s) read at
   prompt 1 and what was extracted from each.
4. Create `dfmax/work/`, `dfmax/dashboard/` (dashboard script also creates them).
5. Record the resolved skill root (the absolute path of this skill folder) in
   `dfmax/config.md` so resume logic can reconstruct it.
6. Run the dashboard script with `--state step0-config --detail "config created"`.
7. Show the user the generated config and ask them to confirm or correct it.
   Do not continue until confirmed.
8. **After confirmation**, run the dashboard update for the *next* step's state —
   `--state step1-brainstorm` (or, if the user already opted to skip an optional step,
   chain through the skips: `--state skipped:step1-brainstorm`, then `--state
   step2-requirements`, and so on) with `--detail "step 0 confirmed"`. This flips the
   config row to `done` and leaves the resume point unambiguous: the next step is
   `current`, not Step 0, so a fresh session never loops back to the config gate.

## Steps 1–8 routing

Each section: input → what to do (see `references/steps.md` for the full how/why) → output → dashboard state.

### Step 1 — Brainstorm  → `step1-brainstorm`
- Input: `dfmax/config.md` + the user's task description.
- Do: explore the problem and candidate approaches with the user; record trade-offs and the
  chosen approach (see `references/steps.md`, step 1).
- Output: `<docs_folder>/design.md` (fill `templates/brainstorm-template.md`; `<docs_folder>`
  is the docs folder from the config, default `docs/`).
- Then: ask **"Grill this draft? (grill-me / no)"** (see *Optional enhancers*; a "no"
  moves straight on).
- Then: dashboard `step1-brainstorm`.

### Step 2 — Requirements  → `step2-requirements`
- Input: `<docs_folder>/design.md`.
- Do: derive numbered, individually testable requirements (fill `templates/requirements-template.md`).
- Output: `<docs_folder>/requirements.md`.
- Then: ask **"Grill the requirements? (grill-me / no)"** (see *Optional enhancers*).
- Then: dashboard `step2-requirements`.

### Step 3 — Branch  → `step3-branch`
- Input: `<docs_folder>/requirements.md`.
- Do: create and check out git branch `dfmax/<feature-name>` (derive the name from the config
  goal; confirm with the user). Record the branch base commit — Step 8's alignment
  protocol needs it.
- Output: active branch.
- Then: dashboard `step3-branch`.

### Step 4 — Code (sub-agent)  → `step4-coding`
- Input: `dfmax/config.md`, `<docs_folder>/requirements.md`, plus any context files listed in the config.
- Do: dispatch a coder sub-agent. Fill `templates/subagent-coder-task-template.md` — the task
  text must be fully self-contained (exact paths, no conversation context).
- If **no sub-agent tool is available** (for example, on Pi when the pi-subagents
  package is missing), say so and offer: (a) install the missing tool — on Pi,
  `pi install npm:pi-subagents` — or
  (b) run the step in-session (you code/test yourself; isolation and context savings are
  lost, everything else works the same). Record the chosen mode in the runlog detail.
- Output: code + docs written into the project by the sub-agent; it returns a summary + file list.
- Record the returned file list in `dfmax/work/last-coder-report.md` for the tester.
- Then: ask **"Optimize code? (ponytail / no)"** (see *Optional enhancers*; offered
  every time Step 4 runs, i.e. once per iteration).
- Then: dashboard `step4-coding --detail "<files written / summary>"`.

### Step 5 — Test/review (sub-agent)  → `step5-testing`
- Input: `dfmax/config.md`, `<docs_folder>/requirements.md`, code paths from the coder report.
- Do: dispatch a tester sub-agent using `templates/subagent-tester-task-template.md`.
- Output: `<docs_folder>/test-report-<date>.md` (per-requirement pass/fail + suggested corrections).
- Then: dashboard `step5-testing --detail "<verdict>"`.

### Step 6 — Iterate  → `step6-iterating`
- Input: the latest test report.
- Do: if the verdict is `PASS` → go to Step 7. If `FAIL(n)` → loop back to Step 4 with the
  suggested corrections appended to the coder task, then Step 5 again.
- Bound: **max 3 iterations**. After the third failing pass, stop and escalate to the user
  with the test report — do not keep looping.
- Then: dashboard `step6-iterating --detail "iteration k/3: <verdict>"` — **every**
  iteration gets its own update, naming the iteration number and verdict, so the runlog
  and the dashboard show the full loop instead of collapsing it into one line.

### Step 7 — Document  → `step7-documenting`
- Input: all project documents under `<docs_folder>/` + the shipped code.
- Do: write the user manual, the artifact list (what was produced, where), and the in/out
  data formats (see `references/steps.md`, step 7).
- Output: `<docs_folder>/manual.md`, `<docs_folder>/artifacts.md`.
- Then: dashboard `step7-documenting`.

### Step 8 — Commit/push  → `step8-commit`
- Input: everything.
- Do: review the diff with the user, commit on the feature branch, merge or push per the
  user's preference (see `references/steps.md`, step 8). When the project was branched
  (Step 3 not skipped), run the **pre-merge alignment protocol** before any merge into
  `main`; the user is in command throughout, nothing is auto-committed without explicit
  approval:
  1. **Detect divergence**: compare the branch base commit (recorded at Step 3) against
     `main` (`git log base..main`). No movement → fast-forward merge, no alignment needed.
  2. **Pre-merge alignment on the feature branch**: `git merge main` into
     `dfmax/<feature>`. The branch then has the entire project picture. Conflicts are
     listed and **the user decides** — the agent may propose resolutions or dispatch the
     coder sub-agent, but never commits resolutions silently.
  3. **Full-project consistency check on the aligned branch**: whole test suite + tester
     sub-agent integration review (never module-level-only: cross-module breakage from
     main-side changes only shows up here). Failures come with diagnostics: which checks
     fail, which side likely caused them, recommended actions.
  4. **Green gate**: only after a green aligned branch → merge into `main`, then run the
     suite once more on `main` as a final sanity check.
  5. **Alignment repairs stay user-approved**: fixes to modules outside the feature's
     scope happen on the aligned branch, only when the user approved them — recorded as
     "alignment repairs", not scope creep. The user may also take over and fix manually.

  If Step 3 was skipped (no branch), the whole merge/alignment phase is skipped and
  Step 8 commits/pushes on the current branch.
- Output: pushed commits; dashboard final state `done`.
- **Verify the commit before claiming done**: after committing, `git status --short`
  must be **empty**, and `git ls-files` must actually contain the files the coder
  reported (a state like "dashboard committed but source/ still untracked" passes an
  eyeball check and silently ships nothing — never accept "clean" from glancing at
  the status output).

## Failure rule

Any step failure (sub-agent error, test infra broken, missing input):
1. Run the dashboard script with `--state failed:<step-state> --detail "<what failed>"`.
2. Report the failure to the user.
3. **Stop.** Resume only on the user's instruction; the failed state in
   `dashboard/status.md` is the resume point.

## Hard rules

- Never edit anything from `dfmax/work/` into deliverables — it is private intermediate state.
- Never skip the dashboard update after a step, success or failure.
- **The dashboard script is the only sanctioned writer of dashboard state.** Never
  hand-edit `status.md`, append to `runlog.md`, or write `dashboard.html` directly:
  the script regenerates the status file, appends the log and rebuilds the HTML in one
  run — hand edits leave the HTML stale and out of sync with the recorded state. If
  the dashboard looks wrong, re-run the script for the current state, never patch the
  files by hand.
- Sub-agent tasks must reference files by exact path; never rely on conversation context.
- Never auto-invoke the optional enhancers (grill-me, ponytail): DFMAX only asks the
  two-option prompts at their designated points (end of Steps 1/2, end of Step 4).
- Keep everything tool-agnostic: no assumptions beyond git + Python 3 + the project's own tooling.
