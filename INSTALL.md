# Installing DFMAX — for beginners

This guide assumes you have never installed a "skill" before. Read the
two-minute background, then follow the section for your agent. If anything
fails, run the checker (`python install.py --check`) and read what it says.

## Background in two minutes

DFMAX is a folder of Markdown instructions (a **skill**) plus one small Python
script. Your AI coding agent (Pi, Claude Code, Codex, …) discovers skills by
scanning known **skills folders** at startup; each subfolder containing a
`SKILL.md` becomes a capability the agent can use. Installing DFMAX therefore
means: **put its folders into a skills folder your agent reads.** That is all
this installer does.

There are two ways to install:

1. **Installer script** (recommended): clone this repo anywhere and run
   `python install.py`. It copies the skills into the right folder for your
   agent and checks the environment.
2. **Pi package** (Pi only): `pi install git:github.com/mcasoni/dfmax` — Pi
   downloads and registers the package itself.

Both achieve the same result. Re-running either is safe (it updates in place).

## What you need

- **Python 3.8 or newer** — check with `python --version`. (Windows: install
  from python.org; tick "Add Python to PATH" during setup.)
- **git** — check with `git --version`. DFMAX uses it for the branch/commit steps.
- Your coding agent, obviously.
- **Pi only:** the `pi-subagents` extension for the sub-agent steps
  (Step 4/5). Claude Code has sub-agents built in. Any other agent without a
  sub-agent tool can still run DFMAX — it offers to run those steps in-session.

## Section 1 — Pi

```console
git clone https://github.com/mcasoni/dfmax
cd dfmax
python install.py
pi install npm:pi-subagents        # only if you don't have it yet (check: pi list)
```

The installer copies the skills into `~/.pi/agent/skills/` (user-level, all
projects). Alternatives:

- Package install instead: `pi install git:github.com/mcasoni/dfmax`.
- Project-level install: copy `skills/dfmax/` into
  `<project>/.agents/skills/dfmax/` — travels with that project's repo.

Verify: start Pi and type `/skill:dfmax` (or just ask for a "guided DFMAX
project").

## Section 2 — Claude Code

Claude Code reads `~/.claude/skills/` and project-level `.claude/skills/`.

```console
git clone https://github.com/mcasoni/dfmax
cd dfmax
python install.py --agent claude
```

Then restart Claude Code and ask for a "guided DFMAX project". Sub-agent steps
use Claude Code's built-in subagents — nothing else to install.

## Section 3 — Codex

```console
git clone https://github.com/mcasoni/dfmax
cd dfmax
python install.py --agent codex
```

Then restart Codex and ask for a "guided DFMAX project". If your Codex build
has no sub-agent tool, DFMAX detects it and offers to run the coding/testing
steps in-session — everything else works the same.

## Section 4 — Any other agent / manual install (no script)

Copy folders with your file manager; no Python needed:

1. Copy the whole `skills/dfmax/` folder into your agent's skills folder
   (common locations: `~/.agents/skills/` — the standard Agent-Skills
   location — or your agent's own, e.g. `~/.pi/agent/skills/` on Pi,
   `~/.claude/skills/` on Claude Code).
2. Optionally copy `skills/grill-me/`, `skills/grilling/`, `skills/ponytail/`
   the same way (DFMAX also works without them; it just skips the offers).
3. Restart your agent.

## Checking your setup

```console
python install.py --check
```

prints a line per requirement — Python, git, your agent, `pi-subagents` (on
Pi), and whether each skill is in place — and changes nothing. `FAIL` lines
tell you what to fix; `WARN` lines tell you what DFMAX will do without it.

Example of a healthy check on Pi:

```
  [OK] Python 3.12.7 (needs 3.8+)
  [OK] git - git version 2.47.1
  [OK] coding agent on PATH: pi
  [OK] pi-subagents installed
  [OK] skill 'dfmax' in C:\Users\you\.pi\agent\skills
  [OK] skill 'grill-me' in C:\Users\you\.pi\agent\skills
  ...
RESULT: core requirements OK
```

## Home Assistant OS / remote servers

DFMAX has no runtime dependencies beyond the agent, git and Python 3 — the
skill itself is Markdown and stdlib Python, so it installs the same way on a
HAOS host or any remote server. Two tips for remote setups:

- Install user-level (`~/.pi/agent/skills/` on Pi) so the skill survives
  container restarts; copy project state (`dfmax/`) along if you want the new
  machine to resume an in-flight project.
- To watch the dashboard from your PC while the agent runs on the server, use
  the dashboard's `--publish` option: DFMAX copies `dashboard.html` to a folder
  your server serves over HTTP (on HAOS: `/config/www/dfmax/`), and you open
  `http://<server>:8123/local/dfmax/dashboard.html` in your browser. You set
  this up in the config's Dashboard section at Step 0 — or ask DFMAX to add it.

## Updating DFMAX — and how you get notified

How you update depends on how you installed:

- **Pi package install** (`pi install git:github.com/mcasoni/dfmax`): run
  `pi update git:github.com/mcasoni/dfmax` — or `pi update --extensions` to
  update every installed package at once. After an update, Pi shows the new
  CHANGELOG entries under **"Extension Updates"** at the next launch: that is
  your automatic "a new revision was installed" notification — nothing to
  configure.
- **Folder-copy install** (`python install.py`): copied skills are static
  files and there is no notification. To update: `git pull` (or re-clone) the
  repository, then re-run `python install.py` (it replaces the copied skills
  in place). An online update check (`--check-update`) is planned — see B10
  in `docs/improvements-backlog.md`.

Note for DFMAX maintainers publishing a new revision: Pi's notification only
fires if the release **bumps `"version"` in `package.json`** and adds a
matching `## [x.y.z] — date` section to `CHANGELOG.md`. Both are already in
place in this repository — keep doing it for every release.

## Uninstalling

Delete the copied folders: `dfmax/`, `grill-me/`, `grilling/`, `ponytail/`
from the skills folder shown by `python install.py --check` — or on Pi,
`pi remove git:github.com/mcasoni/dfmax`. Your projects' `dfmax/` state
folders are untouched by uninstalling.
