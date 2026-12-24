#!/usr/bin/env python3
"""Second brain backup — Python standard library + git only (robocopy on Windows, otherwise shutil).

Two separate backups:
  full      Complete archive, not encrypted: a git bundle (the whole history) + a mirror of the whole folder
            (private pages and raw exports included). Default target: ~/<vault-name>-backup
            (change it with the SECOND_BRAIN_BACKUP environment variable or --target; ideally another disk).
  github    Copy without private content: a snapshot of HEAD without the paths in tools/backup/github-exclude.txt,
            in a separate repo outside the vault. A dry run by default; --push sends it.

Usage:
  python tools/backup.py full [--target X:\\second-brain-backup]
  python tools/backup.py github [--push] [--copy ~/<vault-name>-github]
  python tools/backup.py check <folder>     # safety checks of the copy (the pre-push hook calls this too)
  python tools/backup.py status             # dates of the last backups

Details: tools/backup/README.md
"""
import datetime as dt
import hashlib
import importlib.util
import io
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKUP_DIR = os.path.join(ROOT, "tools", "backup")
EXCLUDE = os.path.join(BACKUP_DIR, "github-exclude.txt")
WORDS = os.path.join(BACKUP_DIR, "sensitive-words.txt")   # in .gitignore, never leaves this computer
ALLOWLIST = os.path.join(BACKUP_DIR, "sensitive-allowlist.txt")
# The default paths carry the name of the vault folder, so two vaults on one computer never share a backup
_NAME = os.path.basename(os.path.normpath(ROOT)) or "second-brain"
DEFAULT_TARGET = os.environ.get("SECOND_BRAIN_BACKUP") or os.path.join(
    os.path.expanduser("~"), _NAME + "-backup")
DEFAULT_COPY = os.path.join(os.path.expanduser("~"), _NAME + "-github")
BUNDLES_KEPT = 10
LINE_FILTERED = ["index.md", "log.md"]   # files filtered line by line in the copy
TEXT_EXT = {".md", ".txt", ".json", ".csv", ".py", ".js", ".html", ".css", ".srt", ".vtt",
            ".yml", ".yaml", ".sh", ".ps1", ".toml", ".ini", ".xml", ""}


def git(*arg, cwd=ROOT, check=True):
    r = subprocess.run(["git", *arg], cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        raise SystemExit(f"git {' '.join(arg)} failed:\n{r.stderr.strip()}")
    return r.stdout


def now():
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M")


# ---------------------------------------------------------------- full

def skipped_folders():
    """Not mirrored: the Python cache and workspace/<agent>/tmp (temporary files)."""
    workspace = os.path.join(ROOT, "workspace")
    return [os.path.join(workspace, a, "tmp") for a in os.listdir(workspace)
            if os.path.isdir(os.path.join(workspace, a, "tmp"))]


def measure(base, skip):
    skip = {os.path.normcase(os.path.abspath(a)) for a in skip}
    n, size = 0, 0
    for k, dirs, names in os.walk(base):
        dirs[:] = [d for d in dirs if d != "__pycache__"
                   and os.path.normcase(os.path.abspath(os.path.join(k, d))) not in skip]
        for a in names:
            n += 1
            size += os.path.getsize(os.path.join(k, a))
    return n, size


def full(target):
    drive = os.path.splitdrive(target)[0]
    if drive and not os.path.isdir(drive + "\\"):
        raise SystemExit(f"No such drive: {drive} (is the external disk plugged in?)")
    bundle_dir = os.path.join(target, "bundle")
    mirror = os.path.join(target, "mirror")
    os.makedirs(bundle_dir, exist_ok=True)
    head = git("rev-parse", "--short", "HEAD").strip()

    # 1. git bundle: the whole history in one file
    bundle = os.path.join(bundle_dir, f"second-brain-{dt.date.today().isoformat()}.bundle")
    git("bundle", "create", bundle, "--all")
    git("bundle", "verify", bundle)
    old = sorted(f for f in os.listdir(bundle_dir) if f.endswith(".bundle"))
    for f in old[:-BUNDLES_KEPT]:
        os.remove(os.path.join(bundle_dir, f))
    print(f"Bundle: {bundle} ({os.path.getsize(bundle) // 1024 // 1024} MB), verified")

    # 2. mirror: the whole folder (.git, raw exports and .env included)
    skip = skipped_folders()
    if shutil.which("robocopy"):
        r = subprocess.run(["robocopy", ROOT, mirror, "/MIR", "/R:1", "/W:1", "/XJ", "/NFL", "/NDL",
                            "/NP", "/NJH", "/XD", "__pycache__", *skip],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode >= 8:
            raise SystemExit(f"robocopy failed (code {r.returncode}):\n{r.stdout[-1500:]}")
    else:   # no robocopy (macOS/Linux): delete the mirror and copy again
        if os.path.isdir(mirror):
            shutil.rmtree(mirror)
        left_out = {os.path.normcase(os.path.abspath(a)) for a in skip}
        shutil.copytree(ROOT, mirror, ignore=lambda d, names: [
            a for a in names if a == "__pycache__"
            or os.path.normcase(os.path.abspath(os.path.join(d, a))) in left_out])

    # 3. verification
    problems = []
    with tempfile.TemporaryDirectory(prefix="backup-verify-") as t:
        clone = os.path.join(t, "clone")
        git("clone", "-q", bundle, clone, cwd=t)
        c_head = git("rev-parse", "--short", "HEAD", cwd=clone).strip()
        c_count = len(git("ls-files", cwd=clone).splitlines())
        count = len(git("ls-tree", "-r", "--name-only", "HEAD").splitlines())
        if c_head != head or c_count != count:
            problems.append(f"bundle: clone HEAD {c_head} / {c_count} files, source {head} / {count}")
    s_n, s_b = measure(ROOT, skip)
    m_n, m_b = measure(mirror, [os.path.join(mirror, os.path.relpath(x, ROOT)) for x in skip])
    if (s_n, s_b) != (m_n, m_b):
        problems.append(f"mirror: {m_n} files / {m_b} bytes, source {s_n} / {s_b} "
                        f"(a file may have changed during the backup; run it again)")
    state = "VERIFIED" if not problems else "PROBLEM"
    line = (f"{now()} | {state} | commit {head} | bundle {os.path.basename(bundle)} "
            f"({c_count} tracked files) | mirror {m_n} files, {m_b // 1024 // 1024} MB\n")
    with open(os.path.join(target, "last-backup.txt"), "w", encoding="utf-8") as f:
        f.write(line)
    with open(os.path.join(target, "backup-history.txt"), "a", encoding="utf-8") as f:
        f.write(line)
    if os.path.normcase(os.path.abspath(target)) != os.path.normcase(os.path.abspath(DEFAULT_TARGET)) \
            and os.path.isdir(DEFAULT_TARGET):
        with open(os.path.join(DEFAULT_TARGET, "last-usb.txt"), "w", encoding="utf-8") as f:
            f.write(f"{line.rstrip()} | target {target}\n")
    print(f"Clone of the bundle: HEAD {c_head}, {c_count} files (source {count})")
    print(f"Mirror: {m_n} files, {m_b // 1024 // 1024} MB (source {s_n} files)")
    for h in problems:
        print("PROBLEM:", h)
    print(state)
    return 0 if not problems else 1


# ---------------------------------------------------------------- github

def exclude_list():
    with open(EXCLUDE, encoding="utf-8") as f:
        return [s.split("#")[0].strip().rstrip("/") for s in f if s.split("#")[0].strip()]


def snapshot(target_dir):
    """Unpacks HEAD into target_dir, deletes the excluded paths and filters lines that point to them."""
    archive = subprocess.run(["git", "archive", "--format=tar", "HEAD"], cwd=ROOT,
                             capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(target_dir, filter="data")
    exclude = exclude_list()
    for y in exclude:
        p = os.path.join(target_dir, y)
        if os.path.isdir(p):
            shutil.rmtree(p)
        elif os.path.isfile(p):
            os.remove(p)
    # an inbox proposal that targets an excluded page (`target:` in the frontmatter) carries that page's content
    removed = []
    for k, _, names in os.walk(os.path.join(target_dir, "inbox")):
        for a in names:
            p = os.path.join(k, a)
            if a.endswith(".md"):
                top = read(p)[:12]
                target = next((x.split(":", 1)[1] for x in top[1:] if x.startswith("target:")), "") \
                    if top[:1] == ["---"] else ""
                if any(y in target for y in exclude):
                    os.remove(p)
                    removed.append(p)
    if removed:
        print(f"inbox: removed {len(removed)} proposal(s) that target an excluded page")

    # The catalogue and the log are filtered line by line: a line that points to an excluded path or contains a
    # sensitive word stays out of the copy (the full backup has it). In other files a match stops the push.
    words = [d for _, d in sensitive_words()]
    for name in LINE_FILTERED:
        p = os.path.join(target_dir, name)
        if not os.path.isfile(p):
            continue
        with open(p, encoding="utf-8") as f:
            lines = f.readlines()
        kept = [s for s in lines
                if not any(y + "/" in s or y + ".md" in s or s.strip().endswith(y) for y in exclude)
                and not any(d.search(s) for d in words)]
        with open(p, "w", encoding="utf-8", newline="") as f:
            f.writelines(kept)
        print(f"{name}: removed {len(lines) - len(kept)} line(s) that point to an excluded page or contain a sensitive word")


def refresh_copy(copy, source):
    for a in os.listdir(copy):
        if a == ".git":
            continue
        p = os.path.join(copy, a)
        shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    for a in os.listdir(source):
        s, d = os.path.join(source, a), os.path.join(copy, a)
        shutil.copytree(s, d) if os.path.isdir(s) else shutil.copy2(s, d)


PRE_PUSH = """#!/bin/sh
# Second brain copy without private content: safety checks before a push (tools/backup.py check).
PY=python
"$PY" -c "" >/dev/null 2>&1 || PY=python3
"$PY" -I -X utf8 "{script}" check "$(pwd)" || {{
  echo "STOPPED: the copy may contain private information; nothing was pushed." >&2
  exit 1
}}
"""


def count_files(base):
    n = 0
    for _, dirs, names in os.walk(base):
        dirs[:] = [d for d in dirs if d != ".git"]
        n += len(names)
    return n


def prepare_copy(copy):
    if not os.path.isdir(os.path.join(copy, ".git")):
        os.makedirs(copy, exist_ok=True)
        git("init", "-q", "-b", "main", cwd=copy)
        # the copy is a new repo: use the same author as the vault, which may be set only locally
        for key in ("user.name", "user.email"):
            value = git("config", key, check=False).strip()
            if value:
                git("config", key, value, cwd=copy)
        print(f"New copy repo created: {copy}")
    hook = os.path.join(copy, ".git", "hooks", "pre-push")
    os.makedirs(os.path.dirname(hook), exist_ok=True)
    with open(hook, "w", encoding="utf-8", newline="\n") as f:
        f.write(PRE_PUSH.format(script=os.path.abspath(__file__).replace("\\", "/")))
    os.chmod(hook, 0o755)


def github(copy, push):
    prepare_copy(copy)
    head = git("rev-parse", "--short", "HEAD").strip()
    with tempfile.TemporaryDirectory(prefix="backup-snapshot-") as t:
        snapshot(t)
        refresh_copy(copy, t)
    problems = check(copy)
    print(f"Copy without private content: {count_files(copy)} files ({copy})")
    if problems:
        print(f"\n{len(problems)} PROBLEM(S) — nothing committed or pushed:")
        for s in problems:
            print("  ", s)
        return 1
    print("Safety checks: 5/5 passed")
    git("add", "-A", cwd=copy)
    if not git("status", "--porcelain", cwd=copy).strip():
        print("No changes, no new commit needed.")
    else:
        message = f"backup {now()} (main {head})"
        git("commit", "-q", "-m", message, cwd=copy)
        print(f"Commit in the copy: {message}")
    if not push:
        print("Dry run: nothing pushed (use --push to send it).")
        return 0
    if not git("remote", cwd=copy).strip():
        print("No remote repo set. Once you have created a private repo:\n"
              f'  git -C "{copy}" remote add origin https://github.com/<user>/second-brain-backup.git')
        return 1
    return subprocess.run(["git", "push", "-u", "origin", "main"], cwd=copy).returncode


# ---------------------------------------------------------------- check

def fingerprint(path, what, line):
    return hashlib.sha1(f"{path}|{what}|{line.strip()}".encode("utf-8")).hexdigest()[:12]


def allowlist():
    prints, paths = set(), []
    if os.path.exists(ALLOWLIST):
        for s in read(ALLOWLIST):
            s = s.split("#")[0].strip()
            if s.startswith("path:"):
                paths.append(s[5:].strip().rstrip("/"))
            elif s:
                prints.add(s)
    return prints, paths


def sensitive_words():
    words = []
    if os.path.exists(WORDS):
        for s in read(WORDS):
            s = s.split("#")[0].strip()
            if not s:
                continue
            if s.startswith("!"):   # ! = case-sensitive
                words.append((s[1:], re.compile(r"(?<!\w)" + re.escape(s[1:]) + r"(?!\w)")))
            else:
                words.append((s, re.compile(r"(?<!\w)" + re.escape(s) + r"(?!\w)", re.IGNORECASE)))
    return words


def text_files(base):
    for k, dirs, names in os.walk(base):
        dirs[:] = [d for d in dirs if d != ".git"]
        for a in names:
            if os.path.splitext(a)[1].lower() in TEXT_EXT:
                p = os.path.join(k, a)
                yield p, os.path.relpath(p, base).replace("\\", "/")


def read(p):
    try:
        with open(p, encoding="utf-8", errors="replace") as f:
            return f.read().splitlines()
    except OSError:
        return []


def private_lines(exclude):
    """Lines of 40+ characters on excluded wiki pages: were they copied as they are into another file?"""
    s = set()
    for y in exclude:
        p = os.path.join(ROOT, y)
        if not (y.startswith("wiki/") and os.path.isdir(p)):
            continue
        for path, _ in text_files(p):
            lines = read(path)
            in_front = lines[:1] == ["---"]
            for no, line in enumerate(lines):
                if in_front:
                    if no > 0 and line.strip() == "---":
                        in_front = False
                    continue
                if len(line.strip()) >= 40:
                    s.add(line.strip())
    return s


def check(base):
    exclude = exclude_list()
    prints, allowed_paths = allowlist()
    problems = []

    # a) no excluded path in the copy
    for y in exclude:
        if os.path.exists(os.path.join(base, y)):
            problems.append(f"[a excluded path] {y} is in the copy")

    # b) no page with sensitivity: high in the frontmatter
    for p, g in text_files(base):
        if g.endswith(".md"):
            top = read(p)[:15]
            if top[:1] == ["---"] and any(re.match(r"sensitivity:\s*high", x) for x in top):
                problems.append(f"[b sensitivity] {g}")

    # c) secret scan (tools/scan_secrets.py, fingerprints relative to the root of the copy)
    spec = importlib.util.spec_from_file_location("scan_secrets", os.path.join(ROOT, "tools", "scan_secrets.py"))
    st = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(st)
    st.ROOT = base
    allowed = st.allowlist()
    for y in st.files([base], False):
        for g, no, name, m, _ in st.scan(y, allowed):
            problems.append(f"[c secret] {g}:{no} {name} {m}")

    # d) local sensitive words (the file is in .gitignore), e) a line copied as it is from a private page
    words = sensitive_words()
    if not os.path.exists(WORDS):
        problems.append("[d word] tools/backup/sensitive-words.txt is missing: the word check could not run")
    private = private_lines(exclude)
    for p, g in text_files(base):
        if any(g == y or g.startswith(y + "/") for y in allowed_paths):
            continue
        for no, line in enumerate(read(p), 1):
            for k, pattern in words:
                if pattern.search(line) and fingerprint(g, k, line) not in prints:
                    problems.append(f"[d word] {g}:{no} '{k}' fingerprint={fingerprint(g, k, line)}")
            if line.strip() in private and fingerprint(g, "private-line", line) not in prints:
                problems.append(f"[e private line] {g}:{no} fingerprint={fingerprint(g, 'private-line', line)}")
    return problems


# ---------------------------------------------------------------- status

def status():
    for name, path in (("Full backup (main)", os.path.join(DEFAULT_TARGET, "last-backup.txt")),
                       ("Full backup (USB)", os.path.join(DEFAULT_TARGET, "last-usb.txt"))):
        print(f"{name}: " + (read(path)[0] if read(path) else "none yet"))
    if os.path.isdir(os.path.join(DEFAULT_COPY, ".git")):
        last = git("log", "-1", "--format=%ci %s", cwd=DEFAULT_COPY, check=False).strip() or "no commit"
        pushed = git("log", "-1", "--format=%ci", "origin/main", cwd=DEFAULT_COPY, check=False).strip()
        print(f"GitHub copy: last commit {last}; last push {pushed or 'never'}")
    else:
        print("GitHub copy: not set up")


def main():
    for stream in (sys.stdout, sys.stderr):   # the Windows console may not be UTF-8
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    a = sys.argv[1:]

    def option(name, default):
        return a[a.index(name) + 1] if name in a and a.index(name) + 1 < len(a) else default

    if a[:1] == ["full"]:
        return full(os.path.expanduser(option("--target", DEFAULT_TARGET)))
    if a[:1] == ["github"]:
        return github(os.path.expanduser(option("--copy", DEFAULT_COPY)), "--push" in a)
    if a[:1] == ["check"] and len(a) > 1:
        s = check(a[1])
        for x in s:
            print(x)
        print(f"{len(s)} problem(s)" if s else "Safety checks passed.")
        return 1 if s else 0
    if a[:1] == ["status"]:
        status()
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main())
