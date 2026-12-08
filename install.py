#!/usr/bin/env python3
"""DFMAX installer and environment checker.

Installs the DFMAX skill (and the skills embedded with it) into your AI coding
agent's skills folder, and checks that everything DFMAX needs is present.

For the absolute beginner:
  - "skills folder" = a folder your coding agent scans at startup; every
    subfolder with a SKILL.md inside becomes a capability the agent can use.
  - This script only copies folders and prints advice. It never touches your
    projects, and it can be re-run safely at any time.

Typical use:
  python install.py            # install for the agent detected on this machine
  python install.py --check    # check only, change nothing
  python install.py --agent pi # force a specific target

Requires only Python 3.8+ (standard library, nothing to pip-install).
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
SKILLS_SRC = REPO_ROOT / "skills"

# All skills shipped in this repo. The first is DFMAX itself; the others are
# the optional enhancers vendored with it (see THIRD-PARTY-NOTICES.md).
ALL_SKILLS = ["dfmax", "grill-me", "grilling", "ponytail"]
DFMAX_ONLY = ["dfmax"]

MIN_PYTHON = (3, 8)


def _home() -> Path:
    return Path.home()


def pi_agent_dir() -> Path:
    """Pi's config directory (honours the PI_CODING_AGENT_DIR override)."""
    env = os.environ.get("PI_CODING_AGENT_DIR")
    if env:
        return Path(env).expanduser()
    return _home() / ".pi" / "agent"


def target_dir(agent: str) -> Path:
    """The skills directory for a given agent."""
    if agent == "pi":
        return pi_agent_dir() / "skills"
    if agent == "claude":
        return _home() / ".claude" / "skills"
    if agent == "codex":
        return _home() / ".codex" / "skills"
    return _home() / ".agents" / "skills"  # the standard Agent-Skills location


def which_any(names: list[str]) -> str | None:
    for name in names:
        found = shutil.which(name)
        if found:
            return name
    return None


def detect_agent(explicit: str | None) -> str:
    """Pick the install target: explicit --agent, else first CLI found on PATH."""
    if explicit:
        return explicit
    found = which_any(["pi", "claude", "codex"])
    return found if found else "generic"


def run_quiet(cmd: list[str]) -> tuple[int, str]:
    """Run a command, return (exit code, combined output). Never raises."""
    try:
        proc = subprocess.run(
            cmd, capture_output=True, text=True, timeout=30,
            encoding="utf-8", errors="replace",
        )
        return proc.returncode, (proc.stdout or "") + (proc.stderr or "")
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 1, str(exc)


def check_python(out: list[str]) -> bool:
    ok = sys.version_info >= MIN_PYTHON
    version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    out.append(f"  [{'OK' if ok else 'FAIL'}] Python {version} (needs 3.8+)")
    return ok


def check_git(out: list[str]) -> bool:
    code, text = run_quiet(["git", "--version"])
    ok = code == 0
    first = text.strip().splitlines()[0] if text.strip() else "not found"
    out.append(f"  [{'OK' if ok else 'WARN'}] git - {first}"
               + ("" if ok else "  (DFMAX needs git for its branching/commit steps)"))
    return ok


def check_agent(out: list[str]) -> str | None:
    found = which_any(["pi", "claude", "codex"])
    if found:
        out.append(f"  [OK] coding agent on PATH: {found}")
    else:
        out.append("  [WARN] no pi/claude/codex CLI on PATH - will use the standard")
        out.append("         ~/.agents/skills/ location (works for agents that read it)")
    return found


def check_pi_subagents(out: list[str]) -> bool | None:
    """True/False when determinable, None when it cannot be checked."""
    pi_path = shutil.which("pi")
    if not pi_path:
        return None
    # Windows: pi is a .CMD shim - subprocess needs the resolved full path.
    code, text = run_quiet([pi_path, "list"])
    if code != 0:
        out.append("  [??] pi-subagents: could not run `pi list` - verify manually:")
        out.append("         pi list   (look for pi-subagents)")
        return None
    ok = "pi-subagents" in text
    state = "installed" if ok else "NOT installed"
    out.append(f"  [{'OK' if ok else 'WARN'}] pi-subagents {state}"
               + ("" if ok else "  (needed for sub-agent steps; install with: pi install npm:pi-subagents;"
                  " DFMAX can also run sub-agent steps in-session without it)"))
    return ok


def check_skills_installed(agent: str, skills: list[str], out: list[str]) -> bool:
    dest = target_dir(agent)
    all_ok = True
    for name in skills:
        present = (dest / name / "SKILL.md").is_file()
        all_ok = all_ok and present
        out.append(f"  [{'OK' if present else 'MISSING'}] skill '{name}' in {dest}")
    return all_ok


def install(agent: str, skills: list[str], out: list[str]) -> None:
    dest = target_dir(agent)
    dest.mkdir(parents=True, exist_ok=True)
    for name in skills:
        src = SKILLS_SRC / name
        if not src.is_dir():
            out.append(f"  [ERROR] source skill missing: {src}")
            continue
        dst = dest / name
        if dst.exists():
            shutil.rmtree(dst)  # re-running the installer updates in place
        shutil.copytree(src, dst)
        out.append(f"  [OK] installed {name} -> {dst}")
    out.append("")
    out.append("Restart your agent (or start a new session) so it discovers the skills.")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Install DFMAX (and its embedded skills) for your AI coding agent.")
    parser.add_argument("--agent", choices=["pi", "claude", "codex", "generic"],
                        help="force the install target (default: auto-detect)")
    parser.add_argument("--check", action="store_true",
                        help="check the environment only; change nothing")
    parser.add_argument("--no-optional", action="store_true",
                        help="install DFMAX only (skip the vendored grill-me/grilling/ponytail)")
    args = parser.parse_args()

    skills = DFMAX_ONLY if args.no_optional else ALL_SKILLS
    agent = detect_agent(args.agent)
    lines: list[str] = []
    status: list[bool] = []

    print("=" * 62)
    print("DFMAX installer / checker")
    print("=" * 62)
    print(f"Target agent : {agent}")
    print(f"Skills dir   : {target_dir(agent)}")
    print()

    if args.check:
        print("Environment check (nothing will be changed):")
        status.append(check_python(lines))
        status.append(check_git(lines))
        found = check_agent(lines)
        check_pi_subagents(lines)
        check_skills_installed(agent, skills, lines)
        print("\n".join(lines))
        print()
        if not all(status):
            print("RESULT: problems found (see FAIL lines above).")
            return 1
        print("RESULT: core requirements OK"
              + ("" if found else " - but no agent CLI was found on PATH."))
        return 0

    print("Environment check:")
    ok = check_python(lines)
    status.append(ok)
    check_git(lines)
    check_agent(lines)
    check_pi_subagents(lines)
    print("\n".join(lines))
    if not ok:
        print("\nPython 3.8+ is required; installation aborted.")
        return 1

    print()
    print(f"Installing {', '.join(skills)}:")
    lines = []
    install(agent, skills, lines)
    print("\n".join(lines))

    if agent == "pi":
        print("Next steps for Pi:")
        print("  1. Sub-agent support:  pi install npm:pi-subagents   (if not installed)")
        print("  2. (Alternative) install as a Pi package instead of this folder copy:")
        print("        pi install git:github.com/mcasoni/dfmax")
        print("  3. Start a project:  run Pi in your project folder and ask for a")
        print('     "guided DFMAX project" (or /skill:dfmax).')
    elif agent == "claude":
        print("Next steps for Claude Code:")
        print("  Restart Claude Code, then ask for a \"guided DFMAX project\".")
        print("  Note: sub-agent steps use Claude Code's built-in subagents.")
    elif agent == "codex":
        print("Next steps for Codex:")
        print("  Restart Codex, then ask for a \"guided DFMAX project\".")
        print("  If your Codex version has no sub-agent tool, DFMAX runs those")
        print("  steps in-session automatically (it will tell you).")
    else:
        print("Next steps:")
        print("  Make sure your agent reads ~/.agents/skills/ (the standard Agent-Skills")
        print("  location). If it uses another folder, re-run with --agent <name>.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
