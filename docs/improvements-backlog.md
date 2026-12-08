# DFMAX Improvements Backlog

> Collected during DFMAX's first end-to-end validation run (v0.2 tutorial run).
> Rule: items are applied to DFMAX at the END of the validation test case, unless the
> user asks earlier. Mark `[x]` when applied.
>
> **Status: all items applied in v0.2.0 (2026-12-08).** Kept as the record of
> how the framework evolved.

## B1 — Dashboard path in config.md (user requirement, 2026-12-06)

- **What:** `config-template.md` gains a **Dashboard** field recording the path to
  `dashboard.html`. During Step 0 this prompt is **mandatory** — propose the default
  `<project>/dfmax/dashboard/dashboard.html`, user confirms or modifies.
- **Where:** `templates/config-template.md`, `SKILL.md` Step 0 prompt list,
  `references/steps.md` Step 0, `references/user-guide.md` (dashboard section +
  folder map).
- **Why:** the user must always know where the live dashboard is — essential on remote
  setups (HAOS) where the path is not obvious from the working folder.
- [x] applied — integrated 2026-12-08

## B2 — `--publish <folder>` flag on update_dashboard.py (HAOS viewing)

- **What:** optional flag that copies the generated `dashboard.html` (and optionally
  `status.md`) to a target folder after every update (e.g. HAOS `/config/www/dfmax/`)
  so a browser can follow `http://<host>:8123/local/dfmax/dashboard.html`.
- **Where:** `scripts/update_dashboard.py` (+ test), config Dashboard field may record
  the publish target.
- **Why:** remote/headless scenarios (HAOS server, Win11 client) — user confirmed the
  copy-to-www workflow is the way they will watch dashboards.
- [x] applied — integrated 2026-12-08 (with 2 unit tests)

## B3 — Skill-root auto-detection on resume

- **What:** at state check, do not blindly trust `## Skill root` in `config.md`
  (per-machine value, stale after a move/clone/reinstall): re-resolve the skill folder
  (project-local `.agents/skills/dfmax` or installed package path), update config if it
  changed, warn if unresolvable.
- **Where:** `SKILL.md` state-check section, `references/steps.md` resume logic.
- **Why:** config copied between machines otherwise breaks the dashboard script path.
- [x] applied — integrated 2026-12-08

## B4 — Resume semantics after Step 0 confirmation (validation finding #1)

- **What:** codify the convention applied on 2026-12-06: when the user confirms the
  config at the Step 0 gate, run the dashboard update for the NEXT step's state
  (`step1-brainstorm` or `skipped:step1-brainstorm` … chain through optional skips) so
  status.md row 0 flips to `done` and "resume point" is never ambiguous with the
  config checklist. Otherwise "status.md wins" would loop back to Step 0 on a fresh
  session.
- **Where:** `SKILL.md` Step 0 item 7 (confirm gate) + recap protocol;
  `references/steps.md` Step 0/resume; `references/user-guide.md` Resuming section.
- [x] applied — integrated 2026-12-08

## B5 — Housekeeping (v0.2 leftover P2s)

- **What:** (a) the validation run's `dfmax/config.md` Docs line pointed at the wrong
  folder (it said `docs/` while the framework's own documents live in a dedicated
  docs folder) — set it to the actual path; (b) an internal plan
  document's task list said "13 PASS" — the suite is larger after the B-era tests…
  cosmetic consistency for the next reader.
- **Why:** the validated run's config is also the reference example users will copy.
- [x] applied — integrated 2026-12-08

## B6 — End-of-reply guidance table becomes part of DFMAX (user requirement, 2026-12-08)

- **What:** the per-reply guidance table — `DFMAX phase | Just completed | Next phase |
  Expected from your prompt` — shall be produced **permanently** as part of DFMAX, at
  the end of every reply, in every step (not only while the dashboard/recap protocol
  runs). It complements the recap protocol (✓/⊘/→/·/✗): the recap narrates progress,
  the table orients the next interaction.
- **Where:** `SKILL.md` (recap/interaction protocol), `references/steps.md` (recap
  protocol section), `references/user-guide.md` (what to expect from DFMAX replies).
- **Why:** user confirmed (2026-12-08, during the validation run) the table is
  "extremely useful" — it states exactly what to type next, which is the core
  usability contract of a guided flow.
- [x] applied — integrated 2026-12-08

## B7 — Step 8 must verify the commit (commit-verification gate)

- **What:** Step 8 (commit) shall *verify* the commit state instead of trusting the
  working tree looks right: after `git add`/`git commit`, require `git status --short`
  to be **empty** (including untracked files) and require `git ls-files` (or
  `git log --stat`) to show the intended files actually tracked. Never report "clean"
  from eyeballing an untracked-directory listing.
- **Why (validation finding #2, 2026-12-08):** during the validation run the coder's 18
  files (`source/`, `tests/`, `README.md`, `docs/manual.md`, the v1 test report) sat
  **untracked for the entire flow** — every DFMAX step passed while only dashboard/
  report artifacts were committed. The miss was caught only at the final integration
  commit. A mandatory post-commit verification would have flagged it at Step 4/5.
- **Where:** `SKILL.md` Step 8; `references/steps.md` Step 8 (add verification
  checklist); `references/user-guide.md` (what Step 8 reports).
- [x] applied — integrated 2026-12-08

## B8 — Dashboard script is the only sanctioned way to change dashboard state (validation finding #3)

- **What:** every dashboard state change during ANY step — including the iteration
  loop steps 6–8 — must go through `scripts/update_dashboard.py --state ... --detail
  "..."` (which atomically writes status.md, appends runlog.md and regenerates
  dashboard.html). Hand-editing `status.md`/`runlog.md` is forbidden; if richer
  per-step detail is needed than the fixed template allows, extend the template
  (e.g. iteration-number field) instead of bypassing the script.
- **Why (validation finding #3, 2026-12-08):** during the validation iterations 1–2 (steps
  6–8) the operator hand-edited status.md/runlog.md and never ran the script —
  dashboard.html stayed frozen at `step5-testing` with a log ending at step 5 through
  two full iteration cycles, while the user was actively watching it.
- **Where:** `SKILL.md` (dashboard protocol), `references/steps.md` (Steps 6/7/8:
  add explicit "run dashboard script" actions, not only at major transitions),
  `references/user-guide.md`.
- [x] applied — integrated 2026-12-08

## B9 — Iterations must be visible as first-class log entries (validation finding #4)

- **What:** each iteration event — user feedback received, requirements update,
  coder dispatched, tester verdict, correction applied — produces its own runlog
  entry labeled `step6-iterating` with the iteration number in the detail ("iteration
  N of max 3: ..."), and the dashboard is regenerated after each so the HTML log the
  user watches always shows the current iteration history. The final iteration
  summary entry alone is not enough.
- **Why (validation finding #4, 2026-12-08):** the run's two iterations were correctly
  recorded in runlog.md but never reached the dashboard the user actually reads
  (HTML stale, see B8) — from the user's view the iterations "did not exist".
  Codifying per-event entries makes an operator's shortcut visible immediately.
- **Where:** `references/steps.md` Step 6 (iteration loop: list the runlog events),
  `SKILL.md` recap protocol, `references/user-guide.md`.
- [x] applied — integrated 2026-12-08

## Post-backlog additions (2026-12-08, after B1–B9)

- **Optional enhancers, explicit-request-only** (user decisions on the mattpocock
  proposals): grill-me offered at the end of Steps 1 and 2, ponytail at the end of
  Step 4 — two-option prompts only, never self-triggered, missing skill → install
  pointer + continue. Both vendored into the package (`skills/grill-me`,
  `skills/grilling`, `skills/ponytail`) with their MIT licenses
  (`THIRD-PARTY-NOTICES.md`); ponytail gained one frontmatter line
  (`disable-model-invocation: true`) — see `skills/ponytail/NOTICE.md`.
- **Graceful no-sub-agent fallback**: if the host agent has no sub-agent tool,
  Steps 4/5 offer to install one (Pi) or run the step in-session; the pipeline
  never blocks.
- **Agent-generic wording**: the skill no longer assumes Pi; install paths cover
  Pi, Claude Code, Codex, and the standard Agent-Skills location.

## Context notes (no code change)

- Sample project graphic portability: do not over-engineer — the HA adaptation will
  be its own work (user, 2026-12-06). The GUI-agnostic core rule in the project's
  `dfmax/config.md` is enough.
- HAOS prerequisites (container needs Node for Pi + git + python3) are documented in
  `docs/tutorial.md`; `update_dashboard.py` is stdlib-only with no
  Windows-specific calls (2026-12-06 review).

## B10 — Update notifications (open, v0.2.1 candidate)

- **What:** give an installed DFMAX a way to learn that a new revision was published.
  (a) **Pi package install** (`pi install git:github.com/mcasoni/dfmax`): already
  covered by Pi's built-in "Extension Updates" changelog notice — Pi shows CHANGELOG
  entries newer than the last seen version at the next launch, matched against the
  `package.json` `version` field. Requirements: each release bumps `package.json`
  version and adds a matching `## [x.y.z]` heading in CHANGELOG.md (true since
  0.2.0). The version *check* is manual: `pi update git:github.com/mcasoni/dfmax`
  (or `pi update --extensions` for all packages) — document this in INSTALL.md and
  MANUAL.md.
  (b) **Copied-skill install** (`python install.py`): no mechanism exists — add
  `python install.py --check-update` (stdlib-only fetch of the raw `package.json`
  from GitHub, compare versions, print "update available: x.y.z" + changelog link);
  optionally a Windows scheduled-task recipe in the manual for a periodic check.
- **Why:** once `install.py` copies skills they are static files; users have no
  signal that a newer revision exists upstream.
- **Status:** open — proposed for v0.2.1 (installer + docs change only).

## B5 — Dashboard lags behind the run (user observation, 2026-12-08 dfmax_test run)

- **What:** the dashboard was only updated when a step *completed* — the browser
  showed a step as pending long after work had moved on, and option decisions
  (grill-me/ponytail accepted, take-or-skip answered "take") were invisible.
- **Where:** `SKILL.md` (Dashboard update section), `references/steps.md`
  (dashboard discipline).
- **Why:** a live dashboard that trails the conversation defeats its purpose —
  the user watches it precisely while a step is running.
- [x] applied — 2026-12-08, three-moment cadence: step start, every
  accepted/declined option, step end

## B6 — Config-disabled steps shown as done (user observation, 2026-12-08 dfmax_test run)

- **What:** steps marked `[disabled]` in the config checklist since Step 0 (here:
  Steps 3 and 8 for a non-versioned project) were rendered `done` when the
  pipeline reached `done`.
- **Where:** `scripts/update_dashboard.py` (config checklist parsing + disabled
  row marker), symbol lists in `SKILL.md`, `references/user-guide.md`,
  `MANUAL.md`, `templates/config-template.md`.
- **Why:** the step table is the run's truth — a step that never ran must never
  read as completed.
- [x] applied — 2026-12-08, new `⊘ disabled` marker + six unit tests
