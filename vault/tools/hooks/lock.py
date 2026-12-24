#!/usr/bin/env python3
"""Automatic check (Claude hook): lock for shared files.

A short-lived lock so that sessions working in the same vault folder take turns writing to the
shared files and to git's shared staging area (git add/commit). Shared files: log.md,
workspace/last-session.md, inbox/open-questions.md, index.md.

As a hook:
  lock.py before   PreToolUse (Edit, Write, Bash, PowerShell). Takes the lock before a write to a shared
                   file or a git add/commit/rm/mv. If another session holds it, waits up to 30 s; if it
                   is still taken, denies that tool call and the agent tries again later.
  lock.py after    PostToolUse (Bash, PowerShell). Releases the lock after a git commit.
  The Stop hook (session_end.py) releases the lock when the turn ends.
By hand:
  lock.py status             who holds the lock, and since when
  lock.py open               force the lock open (when the user says "open the lock")
  lock.py take <session> [s] / lock.py release <session>   for testing

The lock file lives in .git/ and is never committed. It expires after 10 minutes (for a crashed
session). The session is identified by session_id from the hook input. Fail open: if the script
itself fails it blocks nothing and exits silently.
"""
import json, os, re, subprocess, sys, time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHARED = ["log.md", "workspace/last-session.md", "inbox/open-questions.md", "index.md"]
WAIT = 30           # s: longest wait while the lock is taken
INTERVAL = 2        # s: how often to look while waiting
LIFETIME = 600      # s: a lock older than this is void (10 min)
LOCK_NAME = "second-brain-lock.json"

# Commands that write to git's shared staging area: git [options] add|commit|rm|mv
GIT_WRITE = re.compile(r"\bgit(?:\s+-[cC]\s+\S+|\s+--?[\w-]+(?:=\S+)?)*\s+(add|commit|rm|mv)\b")
GIT_COMMIT = re.compile(r"\bgit(?:\s+-[cC]\s+\S+|\s+--?[\w-]+(?:=\S+)?)*\s+commit\b")
# Name of a shared file in the command text (with an optional folder path in front)
NAME = r"(?:log|last-session|open-questions|index)\.md(?![\w.-])"
DIR = r"""(?:[^\s|;&<>'"]*[/\\])?"""
SHARED_NAME = re.compile(r"(?<![\w.-])" + NAME)
# Direct redirection into a shared file: > log.md, >> "workspace/last-session.md", tee -a log.md
REDIRECT = re.compile(r">>?\s*['\"]?" + DIR + NAME + r"|\btee\b(?:\s+-\S+)*\s+['\"]?" + DIR + NAME)
# Tools that count as writing when the command also names a shared file
WRITER = re.compile(
    r"\b(?:sed|perl)\b[^|;&\n]*\s-i|\b(?:Set-Content|Add-Content|Out-File|Copy-Item|Move-Item)\b"
    r"|(?:^|[\s;&|(])(?:cp|mv)\s|\.write\(|write_text\(|open\([^)]*['\"][wa]\+?['\"]",
    re.IGNORECASE)


def git_dir():
    d = os.path.join(ROOT, ".git")
    if os.path.isdir(d):
        return d
    r = subprocess.run(["git", "rev-parse", "--git-dir"], cwd=ROOT, capture_output=True,
                       text=True, encoding="utf-8", timeout=10)
    p = r.stdout.strip()
    if r.returncode != 0 or not p:
        return None
    return p if os.path.isabs(p) else os.path.join(ROOT, p)


def lock_path():
    g = git_dir()
    return os.path.join(g, LOCK_NAME) if g else None


def read(path):
    """Contents of the lock, or None. Half-written or broken file: owner unknown, time taken from the file."""
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return None
    except Exception:
        try:
            return {"session": "?", "time": os.path.getmtime(path)}
        except OSError:
            return None


def write_new(path, data):
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)


def refresh(path, data):
    temp = f"{path}.{os.getpid()}.tmp"
    with open(temp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
    os.replace(temp, path)


def expired(k):
    try:
        return time.time() - float(k.get("time", 0)) > LIFETIME
    except (TypeError, ValueError):
        return True


def take(session, reason, wait=WAIT):
    """(True, None): this session has the lock. (False, lock): another session has it and the wait is over."""
    path = lock_path()
    if not path:
        return True, None
    end = time.time() + wait
    while True:
        data = {"session": session, "time": time.time(),
                "clock": time.strftime("%Y-%m-%d %H:%M:%S"), "reason": reason[:200]}
        try:
            write_new(path, data)
            return True, None
        except (FileExistsError, PermissionError):
            pass
        k = read(path)
        if k is not None and k.get("session") == session:
            refresh(path, data)
            return True, None
        if k is not None and expired(k):
            k2 = read(path)  # before deleting, check once more that it is the same old lock
            if k2 is not None and k2.get("time") == k.get("time") and k2.get("session") == k.get("session"):
                try:
                    os.remove(path)
                except (FileNotFoundError, PermissionError):
                    pass
            k = None
        if time.time() >= end:
            return (False, k) if k is not None else (True, None)
        time.sleep(0.2 if k is None else INTERVAL)


def release(session, force=False):
    """Deletes the lock if this session holds it (or if forced). True: deleted."""
    path = lock_path()
    if not path:
        return False
    k = read(path)
    if k is None or not (force or k.get("session") == session):
        return False
    try:
        os.remove(path)
        return True
    except FileNotFoundError:
        return False


def shared_file(path):
    """Returns the relative name if the path is one of the shared files."""
    if not path:
        return None
    m = re.match(r"^/([a-zA-Z])/(.*)", path)  # Git Bash form /c/Users/...
    if m:
        path = f"{m.group(1)}:/{m.group(2)}"
    if not os.path.isabs(path):
        path = os.path.join(ROOT, path)
    target = os.path.normcase(os.path.abspath(path))
    for r in SHARED:
        if target == os.path.normcase(os.path.abspath(os.path.join(ROOT, r))):
            return r
    return None


def command_reason(command):
    m = GIT_WRITE.search(command)
    if m:
        return f"git {m.group(1)}"
    if SHARED_NAME.search(command) and (REDIRECT.search(command) or WRITER.search(command)):
        return "command writes to a shared file"
    return None


def before(g):
    session = g.get("session_id") or ""
    if not session:
        return
    tool = g.get("tool_name") or ""
    ti = g.get("tool_input") or {}
    reason = None
    if tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        r = shared_file(ti.get("file_path") or ti.get("notebook_path") or "")
        if r:
            reason = f"{tool} {r}"
    elif tool in ("Bash", "PowerShell"):
        n = command_reason(ti.get("command") or "")
        if n:
            reason = f"{tool}: {n}"
    if not reason:
        return
    ok, k = take(session, reason)
    if ok:
        return
    try:
        age = int(time.time() - float(k.get("time", 0)))
    except (TypeError, ValueError):
        age = -1
    message = (f"[Automatic check (Claude hook): lock] Another session holds the lock on the shared files "
               f"(session {(k.get('session') or '?')[:8]}…, taken {age} s ago, task: {k.get('reason', '?')}). "
               f"Waited {WAIT} s and it did not open, so this step was not done. Carry on with your other work now and "
               "try the shared file or git add/commit once more at the end. If it is still taken, tell the user in one "
               "line. The lock expires by itself after 10 minutes; if the user says \"open the lock\": "
               "python tools/hooks/lock.py open")
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                             "permissionDecision": "deny",
                                             "permissionDecisionReason": message}}, ensure_ascii=False))


def after(g):
    session = g.get("session_id") or ""
    if not session or (g.get("tool_name") not in ("Bash", "PowerShell")):
        return
    if GIT_COMMIT.search((g.get("tool_input") or {}).get("command") or ""):
        release(session)


def status():
    path = lock_path()
    k = read(path) if path else None
    if k is None:
        print("No lock.")
        return
    age = int(time.time() - float(k.get("time", 0)))
    void = " (expired, void)" if expired(k) else ""
    print(f"Lock held by session {k.get('session')}, {k.get('clock', '?')} ({age} s ago){void}; "
          f"task: {k.get('reason', '?')}")


def main():
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command in ("before", "after"):
        try:
            g = json.load(sys.stdin)
        except Exception:
            return
        (before if command == "before" else after)(g)
    elif command == "status":
        status()
    elif command == "open":
        print("Lock opened." if release("", force=True) else "There was no lock.")
    elif command == "take" and len(sys.argv) > 2:
        wait = float(sys.argv[3]) if len(sys.argv) > 3 else WAIT
        ok, k = take(sys.argv[2], "by hand", wait)
        print("taken" if ok else f"busy: {k.get('session')}")
    elif command == "release" and len(sys.argv) > 2:
        print("released" if release(sys.argv[2]) else "not released (no lock, or someone else's)")
    else:
        print(__doc__)


if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.exit(0)
