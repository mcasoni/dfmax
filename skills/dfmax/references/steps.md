# DFMAX — Step reference (purpose / how / tips)

The full guide for each step. `SKILL.md` routes here; this document carries the why,
the how, and the reliability tricks. Written to be tool-agnostic: git + Python 3 + the
project's own tooling is all DFMAX assumes.

Legend for each step: **Purpose** = why the step exists. **How** = what you actually do.
**Tips** = automation and reliability tricks.

**Dashboard discipline (applies to every step):** the dashboard script is the only
sanctioned writer of `dfmax/dashboard/` — never hand-edit `status.md`, append to
`runlog.md`, or write `dashboard.html` directly. One script run updates all three
coherently; hand edits leave the HTML stale (the recorded state and the browser view
diverge) and are the classic way an "updated" dashboard ends up frozen at an old step.
If anything looks wrong, re-run the script for the current state.
The cadence is **start-of-step, every accepted/declined option, and end-of-step** (see
SKILL.md → Dashboard update). Steps marked `[disabled]` in `dfmax/config.md` render as
`⊘ disabled` from the first update onward and are never marked done.

---

## Step 0 — Bootstrap/config

**Purpose.** Every later step reads decisions from `dfmax/config.md` instead of re-asking
you. One configuration pass makes the whole flow resumable and portable: copy the `dfmax/`
folder to another machine and the framework knows the project.

**How.** Ask FIRST:

> "Do you have an input file or folder describing the project (spec, README, notes,
> requirements draft)? Give me a path, or press on with questions."

If a path is given: read it — plain text only (`*.md`/`*.txt`/`*.rst`; ignore binaries;
≤ ~1 MB per file). Extract what maps to config fields (name, goal, context/constraints,
languages/tooling, folder conventions, exclusions), draft `config.md` from the template,
show the draft, then ask **only the prompts left blank**. Record the source path(s) and
what was extracted from each in the config's `## Input material` section. If no path:
ask all prompts, one at a time (name → goal → context/constraints → languages/tooling →
folder conventions → **dashboard path** → exclusions). The dashboard-path prompt is
mandatory with a default: propose `<project>/dfmax/dashboard/dashboard.html` and record
the confirmed value (plus the optional `--publish` target folder, e.g. an HAOS www
folder) in the config's Dashboard section. Fill `templates/config-template.md` and write
`dfmax/config.md`. Create `dfmax/work/`, `dfmax/dashboard/`. Run the dashboard script
(`step0-config`). Show the result and get explicit confirmation before moving on.

**After the user confirms the config**, run the dashboard update for the *next* step's
state (`--state step1-brainstorm`, or chain through skips the user already chose:
`--state skipped:step1-brainstorm` then `--state step2-requirements`, …) with
`--detail "step 0 confirmed"`. The config row flips to `done` and the resume point
becomes the next step — a fresh session resumes there instead of looping back to the
config gate.

**Tips.**
- If `dfmax/config.md` already exists, skip straight to reading `dashboard/status.md` —
  step 0 is deliberately idempotent.
- On resume, re-resolve the skill root instead of trusting the config's `## Skill root`
  verbatim: it is a per-machine value that goes stale after a move, clone or reinstall.
  Check `.agents/skills/dfmax` (repo-local) and the installed skill location; if the
  resolved path differs from the config, update the config and continue; if
  unresolvable, ask the user.
- A hand-written config is fine; the template is a contract, not a form. Just keep the
  step checklist section, because resume logic reads it.
- Write the goal as one paragraph, not a feature list — features belong in requirements (step 2).
- Remote setups (HAOS server, headless box): set the Dashboard publish target in the
  config and pass `--publish <folder>` on updates — the dashboard files land in a
  served folder the user's browser can follow, no file-share gymnastics needed.

---

## Step 1 — Brainstorm *(optional — may be skipped with `skipped:step1-brainstorm`)*

**Purpose.** Separate *deciding* from *specifying*. The brainstorm produces a design
decision document; requirements (step 2) then enumerate testable behavior against a fixed
decision, instead of drifting mid-coding.

**How.** With the user: restate the problem from the config goal + task description;
list candidate approaches with honest trade-offs; pick one and record **why**; resolve
open questions explicitly. Fill `templates/brainstorm-template.md` → write
`<docs_folder>/design.md` (the docs folder from the config, default `docs/`). Then ask
**"Grill this draft? (grill-me / no)"** — if accepted, run the grill-me protocol (see
SKILL.md, *Optional enhancers*) and fold the answers into `design.md`. Dashboard:
`step1-brainstorm`.

Skipping is legitimate when the input material already fixes the approach; ask the user
take-or-skip after the recap, and record a skip as
`--state skipped:step1-brainstorm --detail "<reason>"`.

**Tips.**
- Time-box the brainstorm. If no approach is clearly better, pick the one with the fewest
  external dependencies — fewer moving parts, fewer failed iterations.
- Record rejected approaches, not just the winner: iteration 2 often revisits them, and
  re-deriving why option B was rejected wastes a session.
- Carry the config constraints into the design doc's "Constraints carried forward" —
  sub-agents never read your memory, only files.

---

## Step 2 — Requirements

**Purpose.** Turn "what to build" into individually testable statements. This is the
contract for both sub-agents: the coder implements R-ids, the tester verdicts R-ids.
Without it, "done" is an opinion.

**How.** From `design.md`, derive requirements: one behavior per statement, ID `R1, R2…`,
priority `must`/`should`, and an acceptance test sketch written *now*. Fill
`templates/requirements-template.md` → write `<docs_folder>/requirements.md`. Then ask
**"Grill the requirements? (grill-me / no)"** — if accepted, run the grill-me protocol
and fold the answers in. Dashboard: `step2-requirements`.

**Tips.**
- If a statement contains "and", it is two requirements. Split it.
- Sketch the acceptance test while writing the requirement — if you cannot sketch a test,
  the requirement is not testable yet; go back to the design, not to the coder.
- Put genuinely optional behavior at `should`, and tell the tester so: `should` failures
  still count as FAIL but are flagged non-blocking.

---

## Step 3 — Branch *(optional — may be skipped with `skipped:step3-branch`)*

**Purpose.** Isolate the feature's history so iteration (step 6) can be discarded cleanly
and the framework project itself stays stable.

**How.** Create and check out `dfmax/<feature-name>` (derive the name from the goal;
confirm with the user). Record the branch's base commit SHA in
`dfmax/work/branch-base.txt` (`git rev-parse HEAD > dfmax/work/branch-base.txt`) —
Step 8's alignment protocol reads it to detect whether `main` moved. Dashboard:
`step3-branch`.

Skipping is legitimate when the user wants direct work on the current branch; ask
take-or-skip after the recap, and record a skip as
`--state skipped:step3-branch --detail "<reason>"`. When Step 3 is skipped, Step 8 skips
the whole merge/alignment phase too.

**Tips.**
- Run step 3 **before every coding session**, not once per project: sub-agents should
  always find themselves on a feature branch, so a bad iteration never lands on main.
- Name branches after the requirement cluster (`dfmax/room-polygon`), not the date —
  branch names are read months later in `git branch -a`.
- If the user works directly on main for tiny projects, record that in the config's step
  checklist as a disabled step and skip the merge dance in step 8.

---

## Step 4 — Code (sub-agent)

**Purpose.** Keep the main session as a coordinator, not a coder: context stays small, and
the implementation is produced by a worker with exactly one job.

**How.** Fill `templates/subagent-coder-task-template.md`. The task text is the sub-agent's
*entire* world: config path, requirements path, design path, context files, output
expectations, constraints. Dispatch it. Record its returned summary + file list into
`dfmax/work/last-coder-report.md`. Then ask **"Optimize code? (ponytail / no)"** — if
accepted, run the ponytail pass over this iteration's code with the config's
constraints, and update the file list if anything changed (see SKILL.md, *Optional
enhancers*). Dashboard: `step4-coding`.

**Tips.**
- Self-contained prompts are non-negotiable: a sub-agent that needs "what we discussed"
  will invent it. Every input must be a file path.
- Keep context files minimal and explicit — the config's context list is the whitelist.
- After dispatch, diff the returned file list against what actually changed on disk
  (`git status`); a coder that wrote files outside its list is a signal to review before
  testing.

---

## Step 5 — Test/review (sub-agent)

**Purpose.** Independent verification against the requirements, with evidence, from a
worker that cannot edit code — so its findings are untainted by authorship.

**How.** Fill `templates/subagent-tester-task-template.md`: config path, requirements
path, code paths from the last coder report, and the report output path
(`<docs_folder>/test-report-<date>.md`). Dispatch it. Dashboard: `step5-testing`.

**Tips.**
- "No code edits" is the tester's hard constraint; if the report contains fixes applied
  rather than suggested, treat the iteration as invalid and re-run.
- Evidence or it didn't happen: a PASS without a command/output line is an opinion.
  Send the report back for evidence.
- On iteration 2+, hand the tester the previous report as input, so it can verify that
  the *corrections* landed, not just the original requirements.

---

## Step 6 — Iterate

**Purpose.** Bounded refinement loop: coding and testing alternate until the requirements
pass, with a hard stop so a stuck feature escalates instead of looping forever.

**How.** Read the latest test report. `PASS` → step 7. `FAIL(n)` → back to step 4 with
the suggested corrections appended to the coder task, then step 5 again. Maximum **3
iterations**; on the third failure, stop and present the test report to the user.
Dashboard: `step6-iterating` with iteration count in `--detail` — one update **per
iteration**, `--detail "iteration k/3: <verdict>"`, so the runlog records the whole
loop. After each iteration, check the runlog actually gained a line for it (`grep
"step6-iterating" dfmax/dashboard/runlog.md`) — the dashboard detail card collapses
repeats, but the runlog table and `grep` prove the loop happened.

**Tips.**
- **Commit after each passing iteration.** A green state in git is a resume point that
  survives every later mistake.
- When appending corrections to the coder task, quote the tester's correction text
  verbatim — paraphrasing corrections is how fixes drift.
- If the same requirement fails twice, the problem is usually the requirement (ambiguous)
  or the design (wrong approach) — escalate to the user instead of a third identical pass.

---

## Step 7 — Document *(optional — may be skipped with `skipped:step7-documenting`)*

**Purpose.** The deliverable outlives the session. A manual, an artifact list, and the
in/out data formats make the project usable and handover-able without reverse-engineering.

**How.** Write `<docs_folder>/manual.md` (how to install/run/use) and
`<docs_folder>/artifacts.md` (what was produced, where, and the input/output formats of
each data file). Source: all artifacts under `<docs_folder>/` + the shipped code.
Dashboard: `step7-documenting`.

Skipping is legitimate for throwaway/prototype work; ask take-or-skip after the recap,
and record a skip as `--state skipped:step7-documenting --detail "<reason>"`.

**Tips.**
- Document the *data formats* first (JSON schemas, file layouts) — they are what breaks
  silently between versions, and the user asked for them explicitly.
- Generate the artifact list from `git log` + the coder reports, not from memory.

---

## Step 8 — Commit/push

**Purpose.** Ship. Everything on the feature branch is reviewed with the user, committed,
merged and/or pushed, and the dashboard records the final state.

**How.** Review the full diff with the user; commit on the feature branch; merge to main
and/or push per the user's preference. Dashboard: `step8-commit`, then `done` when the
pipeline is complete.

When the project was branched (Step 3 not skipped) and `main` moved since the branch
point, run the **pre-merge alignment protocol** before any merge into `main` — the user
is in command throughout, nothing is auto-committed without explicit approval:

1. **Detect divergence**: compare the branch base commit (recorded at Step 3 in
   `dfmax/work/branch-base.txt`) against `main` (`git log base..main`). No movement →
   fast-forward merge, no alignment needed.
2. **Pre-merge alignment on the feature branch**: `git merge main` into
   `dfmax/<feature>`. After this the branch has the entire project picture (main's
   latest + feature work), so whole-project checks are meaningful here. Git handles the
   textual side; conflicts are listed and **the user decides** — the agent may propose
   resolutions or dispatch the coder sub-agent, but never commits resolutions silently.
3. **Full-project consistency check on the aligned branch**: whole test suite + tester
   sub-agent integration review. Never module-level-only checks: cross-module breakage
   from main-side changes only shows up at this level. Failures come with diagnostics:
   which checks fail, which side likely caused them (main change vs. feature change),
   and recommended actions.
4. **Green gate**: only after a green aligned branch → merge into `main`, then run the
   suite once more on `main` as a final sanity check.
5. **Alignment repairs stay user-approved**: fixes to modules outside the feature's
   scope happen on the aligned branch, only when the user approved them — recorded as
   "alignment repairs", not scope creep. The user may also take over and fix manually.

If Step 3 was skipped (no branch), the whole merge/alignment phase is skipped and Step 8
commits/pushes on the current branch.

**Tips.**
- One commit per coherent change, messages in the repo's existing style
  (`feat(...):`, `docs(...):`).
- Never commit `dfmax/work/` — it is gitignored; verify with `git status` that nothing
  from it is staged.
- Push only on explicit user instruction; the commit is the checkpoint, the push is publication.
- **Verify the commit, do not eyeball it.** After committing: `git status --short` must
  be empty, and `git ls-files` must contain every file the coder reported. Untracked
  deliverables (`?? source/`) are invisible to a glance at the status output but ship
  nothing — this exact miss happened in the dogfooding run, when dashboard/report
  artifacts were committed while the whole application source sat untracked across the
  entire flow. The commit step is only done when the tracked tree matches the report.

---

## Failure handling (all steps)

1. Dashboard: `--state failed:<step-state> --detail "<what failed>"`.
2. Report to the user with the concrete error.
3. Stop. The failed state in `dashboard/status.md` is the resume anchor.

Do not retry a failed step more than once without new information — a second identical
failure is a design or environment problem, escalate.
