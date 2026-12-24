#!/usr/bin/env python3
"""Second brain health check — Python standard library + git only.

Shows with one command whether the vault's safeguards work:
  1. Backup      is the last full backup at the main target VERIFIED (warning if older than 8 days), last external
                 (USB) backup (warning if older than 30 days or missing), last push of the GitHub copy
                 (warning if older than 7 days). Same files as `python tools/backup.py status`.
  2. Git hook    is core.hooksPath = tools/git-hooks, and is the pre-commit file there.
  3. Secrets     does scan_secrets.py find 0 secrets in the files git tracks.
  4. Claude hook are the session start/end and lock scripts set in .claude/settings.json, and do they exist.
  5. Commit      are there uncommitted changes.

Usage:
  python tools/health.py
  python tools/health.py --backup-dir X:\\none --copy X:\\none   # test: trigger warnings with wrong targets

Each item prints OK or WARN. Exit code 1 if there is a warning, otherwise 0.
The script changes no file and pushes nothing.
"""
import datetime as dt
import importlib.util
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOOK_SCRIPTS = {   # event → expected script (must be in settings.json and the file must exist)
    "SessionStart": "tools/hooks/session_start.py",
    "PreToolUse": "tools/hooks/lock.py",
    "PostToolUse": "tools/hooks/lock.py",
    "Stop": "tools/hooks/session_end.py",
}
MAIN_DAYS, USB_DAYS, GITHUB_DAYS = 8, 30, 7


def module(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "tools", f"{name}.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def git(*arg, cwd=ROOT):
    r = subprocess.run(["git", *arg], cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r.stdout.strip() if r.returncode == 0 else ""


def age_days(date):
    return (dt.datetime.now() - date).total_seconds() / 86400


def last_backup(path):
    """Line of last-backup.txt / last-usb.txt → (line, date, verified?); None if there is no file."""
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        line = f.read().strip()
    m = re.match(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2})", line)
    date = dt.datetime.strptime(m.group(1), "%Y-%m-%d %H:%M") if m else None
    return line, date, "| VERIFIED |" in line


def full_backup_item(name, record, max_days, missing):
    if not record:
        return False, name, missing
    line, date, ok = record
    days = age_days(date) if date else None
    if not ok:
        return False, name, f"NOT VERIFIED — {line}"
    if days is None or days > max_days:
        return False, name, f"older than {max_days} days — {line}"
    return True, name, f"{date:%Y-%m-%d %H:%M}, VERIFIED ({days:.0f} days ago)"


def check_backup(backup_dir, copy):
    result = [
        full_backup_item("Full backup (main)", last_backup(os.path.join(backup_dir, "last-backup.txt")), MAIN_DAYS,
                         f"none yet ({backup_dir}) — `python tools/backup.py full`"),
        full_backup_item("Full backup (USB)", last_backup(os.path.join(backup_dir, "last-usb.txt")), USB_DAYS,
                         "none yet — plug in an external disk, `python tools/backup.py full --target <disk path>`"),
    ]
    if not os.path.isdir(os.path.join(copy, ".git")):
        result.append((False, "GitHub copy", f"not set up ({copy})"))
        return result
    pushed = git("log", "-1", "--format=%ci", "origin/main", cwd=copy)
    if not pushed:
        result.append((False, "GitHub copy", "never pushed"))
        return result
    days = age_days(dt.datetime.strptime(pushed[:19], "%Y-%m-%d %H:%M:%S"))
    if days > GITHUB_DAYS:
        result.append((False, "GitHub copy", f"last push {pushed[:16]}, older than {GITHUB_DAYS} days — "
                       "`python tools/backup.py github`, then `--push` once the user approves"))
    else:
        result.append((True, "GitHub copy", f"last push {pushed[:16]} ({days:.0f} days ago)"))
    return result


def check_git_hook():
    path = git("config", "core.hooksPath")
    if path.replace("\\", "/").rstrip("/") != "tools/git-hooks":
        return [(False, "Git hook", f"core.hooksPath = '{path or '(empty)'}' — "
                 "`git config core.hooksPath tools/git-hooks`")]
    if not os.path.isfile(os.path.join(ROOT, "tools", "git-hooks", "pre-commit")):
        return [(False, "Git hook", "core.hooksPath is right but tools/git-hooks/pre-commit is missing")]
    return [(True, "Git hook", "core.hooksPath = tools/git-hooks, pre-commit in place")]


def check_secrets():
    st = module("scan_secrets")
    allowed = st.allowlist()
    files = [d for d in git("ls-files", "-z").split("\0") if d]
    found = []
    for d in files:
        found.extend(st.scan(os.path.join(ROOT, d), allowed))
    if found:
        sample = ", ".join(sorted({f"{g}:{no}" for g, no, *_ in found})[:3])
        return [(False, "Secret scan", f"{len(found)} possible secret(s) ({sample}…) — "
                 "details: `python tools/scan_secrets.py`")]
    return [(True, "Secret scan", f"0 findings in {len(files)} tracked files")]


def check_claude_hooks():
    try:
        with open(os.path.join(ROOT, ".claude", "settings.json"), encoding="utf-8") as f:
            hooks = json.load(f).get("hooks", {})
    except (OSError, ValueError) as e:
        return [(False, "Claude hooks", f"cannot read .claude/settings.json: {e}")]
    missing = []
    for event, script in HOOK_SCRIPTS.items():
        commands = [h.get("command", "") for group in hooks.get(event, []) for h in group.get("hooks", [])]
        if not any(script in k for k in commands):
            missing.append(f"{event}: {script} is not set")
        elif not os.path.isfile(os.path.join(ROOT, script)):
            missing.append(f"{event}: {script} does not exist")
    if missing:
        return [(False, "Claude hooks", "; ".join(missing))]
    return [(True, "Claude hooks", "session start, lock (before/after) and session end are set and in place")]


def check_commit():
    lines = [s for s in git("status", "--porcelain").splitlines() if s.strip()]
    if lines:
        untracked = sum(1 for s in lines if s.startswith("??"))
        return [(False, "Uncommitted", f"{len(lines)} change(s) ({untracked} untracked) — `git status`")]
    return [(True, "Uncommitted", "0 changes")]


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    a = sys.argv[1:]

    def option(name, default):
        return a[a.index(name) + 1] if name in a and a.index(name) + 1 < len(a) else default

    backup = module("backup")
    backup_dir = option("--backup-dir", backup.DEFAULT_TARGET)
    copy = option("--copy", backup.DEFAULT_COPY)

    print(f"Second brain health check — {dt.datetime.now():%Y-%m-%d %H:%M}\n")
    result = []
    for part, fn in (("Backup", lambda: check_backup(backup_dir, copy)),
                     ("Git hook", check_git_hook), ("Secrets", check_secrets),
                     ("Claude hooks", check_claude_hooks), ("Commit", check_commit)):
        try:
            result.extend(fn())
        except Exception as e:   # if one check crashes, the others still run
            result.append((False, part, f"check did not run: {type(e).__name__}: {e}"))
    width = max(len(name) for _, name, _ in result)
    for ok, name, message in result:
        print(f"{'OK  ' if ok else 'WARN'}  {name.ljust(width)}  {message}")
    warnings = sum(1 for ok, *_ in result if not ok)
    print(f"\n{len(result) - warnings} ok, {warnings} warning(s).")
    return 1 if warnings else 0


if __name__ == "__main__":
    sys.exit(main())
