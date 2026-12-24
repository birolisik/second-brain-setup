#!/usr/bin/env python3
"""Automatic check (Claude hook): session start — SessionStart.

Runs when a session opens or resumes, after /clear and after the context is compacted. Gives the
agent a short context: the top card of last-session.md, the number of uncommitted changes, the
language to use and a reminder of the reading order (CLAUDE.md). After a compact it also lists the
titles of the top 3 cards. At most once a day it checks whether a new engine version is out
(config.json → update_check; silent on a network error).
Python standard library only. Exits silently on an error; it never blocks the session.
"""
import datetime, json, os, re, subprocess, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CARD_FILE = os.path.join(ROOT, "workspace", "last-session.md")
CONFIG = os.path.join(ROOT, "config.json")
VERSION_FILE = os.path.join(ROOT, "engine", "VERSION")
CHECK_FILE = os.path.join(ROOT, "workspace", ".update-check.json")

TITLE_COUNT = 3


def config():
    try:
        with open(CONFIG, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def cards():
    try:
        with open(CARD_FILE, encoding="utf-8") as f:
            text = f.read()
    except OSError:
        return []
    return [("## " + p).strip() for p in text.split("\n## ")[1:]]


def change_count():
    try:
        out = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT,
                             capture_output=True, text=True, encoding="utf-8", timeout=20)
    except Exception:
        return None
    if out.returncode != 0:
        return None
    return len([s for s in out.stdout.splitlines() if s.strip()])


def version_tuple(s):
    """'v1.2.0' → (1, 2, 0); None if it cannot be read."""
    try:
        return tuple(int(p) for p in re.findall(r"\d+", s.strip().lstrip("vV").split("-")[0])[:3])
    except Exception:
        return None


def update_line(cfg):
    """One-line notice if a new version is out, otherwise None. Never raises; adds about 3 s at most."""
    try:
        if not cfg.get("update_check"):
            return None
        repo = str(cfg.get("repo", "")).strip()
        if not repo or repo.startswith("OWNER/"):
            return None
        today = datetime.date.today().isoformat()
        try:
            with open(CHECK_FILE, encoding="utf-8") as f:
                if json.load(f).get("last") == today:
                    return None
        except Exception:
            pass
        # Whether it works or fails, it is not tried again today
        try:
            with open(CHECK_FILE, "w", encoding="utf-8") as f:
                json.dump({"last": today}, f)
        except Exception:
            pass
        with open(VERSION_FILE, encoding="utf-8") as f:
            local = f.read().strip()
        request = urllib.request.Request(f"https://api.github.com/repos/{repo}/releases/latest",
                                         headers={"User-Agent": "second-brain-template"})
        with urllib.request.urlopen(request, timeout=3) as r:
            new = str(json.load(r).get("tag_name", "")).strip().lstrip("vV")
        if version_tuple(new) and version_tuple(local) and version_tuple(new) > version_tuple(local):
            return (f"A new version is out: {new} (installed: {local}). Tell the user in one line, in their language, "
                    "that they can say \"update\" to install it.")
    except Exception:
        pass
    return None


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        data = {}
    source = data.get("source", "startup")
    cfg = config()

    lines = ["[Automatic check (Claude hook): session start] Second brain vault."]
    if cfg.get("language"):
        lines.append(f"Language: talk to the user and write notes in {cfg['language']} (config.json). File names, "
                     "frontmatter fields and tag words stay in English.")
    if source == "compact":
        lines.append("The context was just compacted. If the session card is out of date, write it (rule 12); "
                     "in a long session, warn the user (rule 13).")
    lines.append("Reading order (CLAUDE.md): wiki/me/identity.md + index.md + the card below; "
                 "then only the pages the task needs.")
    deck = cards()
    if deck:
        lines.append("Last session card (workspace/last-session.md, top one):\n" + deck[0])
    if source == "compact" and len(deck) > 1:
        titles = "\n".join("- " + k.splitlines()[0][3:] for k in deck[:TITLE_COUNT])
        lines.append("Top cards (if the top one is not from your session, read your own card in "
                     "workspace/last-session.md or workspace/archive/):\n" + titles)
    n = change_count()
    if n:
        lines.append(f"Git: {n} uncommitted change(s) (they may belong to another session or to the user; "
                     "leave them alone if they are not yours).")
    notice = update_line(cfg)
    if notice:
        lines.append(notice)

    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart",
                                             "additionalContext": "\n".join(lines)}},
                     ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        sys.exit(0)
