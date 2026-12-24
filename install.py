#!/usr/bin/env python3
"""Second brain installer — Python standard library only.

Following INSTALL.md, Claude asks the user the questions, writes the answers to a JSON file and runs this:

    python install.py --target "C:/Users/alex/Documents/MyBrain" --answers answers.json

Fields of answers.json (all text unless noted, all may be empty):
    language ("English", "Türkçe", …), name, call_me, about, work, expectations, sources,
    extra_rules (list), update_check (true/false), git_name, git_email

Exit codes: 0 done · 2 target not suitable · 3 package incomplete · 4 git error (the vault was still installed)
"""
import argparse
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys

PACKAGE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(PACKAGE, "vault")
SKIP = {"__pycache__", ".DS_Store", "Thumbs.db"}
FILLED = ("CLAUDE.md", "index.md", "wiki/me/identity.md", "wiki/rules/rules.md", "wiki/decisions/decision-log.md")

# Output must not crash when the Windows console is not UTF-8
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except Exception:
        pass


def digest(path):
    """sha256 that ignores line-ending differences (CRLF/LF); binary files are hashed as they are."""
    with open(path, "rb") as f:
        data = f.read()
    if b"\0" not in data:
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def python_command():
    """Command for the hooks: the first name that really works on this computer."""
    for name in ("python", "python3"):
        if not shutil.which(name):
            continue
        try:
            r = subprocess.run([name, "-c", "import sys; print(sys.version_info[0])"],
                               capture_output=True, text=True, timeout=15)
            if r.returncode == 0 and r.stdout.strip() == "3":
                return name
        except Exception:
            pass
    return "python"


def write_settings(target, py):
    template = os.path.join(target, "engine", "settings.template.json")
    if not os.path.isfile(template):
        return
    with open(template, encoding="utf-8") as f:
        text = f.read().replace("{{PYTHON}}", py)
    os.makedirs(os.path.join(target, ".claude"), exist_ok=True)
    with open(os.path.join(target, ".claude", "settings.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def write_json(path, data):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def fill(path, table):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    for k, v in table.items():
        text = text.replace("{{%s}}" % k, v)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def git(target, *args):
    return subprocess.run(["git", "-C", target] + list(args), capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def main():
    p = argparse.ArgumentParser(description="Installs a second brain into a folder.")
    p.add_argument("--target", required=True, help="Folder for the vault")
    p.add_argument("--answers", required=True, help="Answers to the setup questions (JSON)")
    p.add_argument("--allow-non-empty", action="store_true",
                   help="Install even if the target has other files (only if the user agreed)")
    p.add_argument("--no-git", action="store_true", help="Skip git init and the first commit")
    a = p.parse_args()

    manifest_path = os.path.join(PACKAGE, "engine-manifest.json")
    if not os.path.isdir(SOURCE) or not os.path.isfile(manifest_path):
        print("ERROR: vault/ or engine-manifest.json is missing; the package may be incomplete.", file=sys.stderr)
        return 3
    with open(manifest_path, encoding="utf-8") as f:
        manifest = json.load(f)
    with open(a.answers, encoding="utf-8-sig") as f:
        c = json.load(f)

    def answer(key, default=""):
        return (c.get(key) or "").strip() or default

    target = os.path.abspath(os.path.expanduser(a.target))
    if os.path.isfile(os.path.join(target, "engine", "state.json")):
        print("STOPPED: there is already a second brain in this folder. Follow UPDATE.md instead of installing.",
              file=sys.stderr)
        return 2
    if os.path.isdir(target):
        present = [x for x in os.listdir(target) if x not in SKIP]
        if present and not a.allow_non_empty:
            print("STOPPED: the target folder is not empty (%d items: %s). Ask the user; if they agree, run again "
                  "with --allow-non-empty." % (len(present), ", ".join(sorted(present)[:5])), file=sys.stderr)
            return 2
    os.makedirs(target, exist_ok=True)

    # 1. Copy (never overwrite a file of the same name; report it)
    kept, copied = [], set()
    for base, dirs, names in os.walk(SOURCE):
        dirs[:] = [k for k in dirs if k not in SKIP]
        rel_base = os.path.relpath(base, SOURCE)
        os.makedirs(os.path.join(target, rel_base), exist_ok=True)
        for d in names:
            if d in SKIP:
                continue
            rel = os.path.normpath(os.path.join(rel_base, d)).replace(os.sep, "/")
            if os.path.exists(os.path.join(target, rel)):
                kept.append(rel)
                continue
            shutil.copy(os.path.join(base, d), os.path.join(target, rel))
            copied.add(rel)

    # Word list for the GitHub copy: not in git (.gitignore), created empty here
    words = os.path.join(target, "tools", "backup", "sensitive-words.txt")
    if not os.path.exists(words):
        with open(words, "w", encoding="utf-8", newline="\n") as f:
            f.write("# Words that must never reach the GitHub copy (names, addresses, companies…), one per line.\n"
                    "# This file is not in git. Put ! in front of a word to make it case-sensitive.\n")

    # 2. Fill in the placeholders, only in files that were copied just now
    today = datetime.date.today().isoformat()
    name = answer("name", "Owner")
    empty = "(Nothing yet; tell Claude and the librarian adds it.)"
    extra = [k.strip() for k in (c.get("extra_rules") or []) if k and k.strip()]
    table = {
        "NAME": name,
        "CALL_ME": answer("call_me", name),
        "LANGUAGE": answer("language", "English"),
        "DATE": today,
        "ABOUT": answer("about", empty),
        "WORK": answer("work", empty),
        "EXPECTATIONS": answer("expectations", empty),
        "SOURCES": answer("sources", "None yet."),
        "EXTRA_RULES": "\n".join("- " + k for k in extra) if extra else
            "- (None yet. Add one by telling Claude \"add a rule: …\".)",
    }
    for rel in FILLED:
        if rel in copied:
            fill(os.path.join(target, rel), table)

    if "config.json" in copied:
        path = os.path.join(target, "config.json")
        with open(path, encoding="utf-8") as f:
            cfg = json.load(f)
        cfg.update(name=name, call_me=table["CALL_ME"], language=table["LANGUAGE"],
                   update_check=bool(c.get("update_check", True)))
        write_json(path, cfg)

    # 3. .claude/settings.json (hooks) with this computer's python command
    py = python_command()
    if ".claude/settings.json" not in kept and not os.path.exists(os.path.join(target, ".claude", "settings.json")):
        write_settings(target, py)
    else:
        kept.append(".claude/settings.json")

    # 4. Engine state: the fingerprint of every engine file as shipped
    missing = [rel for rel in sorted(manifest["files"]) if not os.path.isfile(os.path.join(target, rel))]
    write_json(os.path.join(target, "engine", "state.json"), {
        "version": manifest["version"], "installed": today, "updated": today, "python": py,
        "files": {rel: h for rel, h in sorted(manifest["files"].items()) if rel not in missing}})

    # 5. Git: repo, secret scan before each commit, first commit
    git_result = "skipped"
    if not a.no_git:
        if not shutil.which("git"):
            git_result = "git not found"
        else:
            if not os.path.isdir(os.path.join(target, ".git")):
                git(target, "init", "-q", "-b", "main")
            git(target, "config", "core.hooksPath", "tools/git-hooks")
            git(target, "config", "core.quotepath", "false")
            if c.get("git_name"):
                git(target, "config", "user.name", c["git_name"])
            if c.get("git_email"):
                git(target, "config", "user.email", c["git_email"])
            # Without an identity git cannot commit: set one for this repo only
            if not git(target, "config", "user.name").stdout.strip():
                git(target, "config", "user.name", name)
            if not git(target, "config", "user.email").stdout.strip():
                git(target, "config", "user.email", "second-brain@localhost")
            git(target, "add", "-A")
            # On macOS/Linux git only runs hooks that are executable
            git(target, "update-index", "--chmod=+x", "tools/git-hooks/pre-commit")
            try:
                os.chmod(os.path.join(target, "tools", "git-hooks", "pre-commit"), 0o755)
            except OSError:
                pass
            r = git(target, "commit", "-q", "-m", "install: second brain %s" % manifest["version"])
            git_result = "first commit done" if r.returncode == 0 else \
                "commit failed: " + (r.stderr or r.stdout).strip()[:300]

    print(json.dumps({
        "status": "done", "vault": target, "version": manifest["version"], "python": py, "git": git_result,
        "kept_existing_files": sorted(set(kept)), "missing_engine_files": missing,
    }, ensure_ascii=False, indent=2))
    return 4 if git_result.startswith("commit failed") else 0


if __name__ == "__main__":
    sys.exit(main())
