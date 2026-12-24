#!/usr/bin/env python3
"""Automatic check (Claude hook): session end — Stop.

Runs when Claude finishes a reply. If the vault has uncommitted changes it stops the agent ONCE with a
reminder: a log.md line + commit if the work is done (rule 9), a session card if a meaningful session is
over (rule 12). On the second stop (stop_hook_active) it does nothing, so it cannot loop. Exits silently
on an error. Whenever it does not stop the agent, it releases the shared-file lock (lock.py) if this
session holds it; if it does stop the agent, the lock opens on the commit anyway (lock.py after).
"""
import json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def changed():
    out = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT,
                         capture_output=True, text=True, encoding="utf-8", timeout=20)
    if out.returncode != 0:
        return []
    return [s[3:].strip() for s in out.stdout.splitlines() if s.strip()]


def release_lock(data):
    """Release the shared-file lock if this session holds it. An error does not stop the work."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import lock
        lock.release(data.get("session_id") or "")
    except Exception:
        pass


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        data = {}
    if data.get("stop_hook_active"):
        release_lock(data)
        return
    files = changed()
    if not files:
        release_lock(data)
        return
    sample = ", ".join(files[:6]) + (f" (+{len(files) - 6})" if len(files) > 6 else "")
    reason = (f"[Automatic check (Claude hook): session end] The vault has {len(files)} uncommitted change(s): {sample}. "
              + ("" if "log.md" in files else "log.md has no line for this work. ")
              + "If the work is done: add a line to log.md (read it again first, only append) and commit only the files "
                "YOU changed in this session (rule 9; do not use --no-verify). If a meaningful session is over, also write "
                "the session card (rule 12). If the work is unfinished, you are asking the user something, or the changes "
                "are not yours (the user's note, another session), do nothing, keep your reply short and stop.")
    print(json.dumps({"decision": "block", "reason": reason}, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.exit(0)
