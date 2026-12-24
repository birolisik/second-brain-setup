#!/usr/bin/env python3
"""Second brain updater — Python standard library only.

Run from the package of the NEW version (UPDATE.md downloads it):

    python update.py --vault "C:/…/MyBrain"                                  # plan only (writes nothing)
    python update.py --vault "C:/…/MyBrain" --apply --decisions decisions.json

The plan names one action for every engine file:
    replace   — the user has not touched the file; the new version is written
    add       — a file that is new in this version
    delete    — removed in this version, and the user has not touched it
    same      — already up to date
    conflict  — the user changed or deleted the file; not applied without
                {"path": "new" | "mine"} in decisions.json.
                With "new" the user's copy is kept as <path>.mine-YYYYMMDD.
User files (wiki, raw, inbox, workspace, index, log, CLAUDE.md, config.json) are never touched.

Exit codes: 0 done · 1 conflicts waiting for a decision · 2 vault not suitable · 3 git not clean
"""
import argparse
import datetime
import json
import os
import shutil
import subprocess
import sys

PACKAGE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PACKAGE)
sys.dont_write_bytecode = True
from install import digest, write_json, write_settings  # noqa: E402  (same package, same version)

SOURCE = os.path.join(PACKAGE, "vault")


def version_tuple(s):
    try:
        return tuple(int(x) for x in s.strip().lstrip("vV").split("."))
    except ValueError:
        return (0,)


def read_json(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def make_plan(vault, old, new):
    old_f, new_f = old.get("files", {}), new["files"]
    plan = []
    for path in sorted(set(old_f) | set(new_f)):
        local = os.path.join(vault, path)
        there = os.path.isfile(local)
        h = digest(local) if there else None
        if path in new_f:
            if there and h == new_f[path]:
                action, why = "same", ""
            elif not there and path not in old_f:
                action, why = "add", "new file"
            elif not there:
                action, why = "conflict", "the user deleted this engine file"
            elif path in old_f and h == old_f[path]:
                action, why = "replace", ""
            elif path in old_f:
                action, why = "conflict", "the user changed the file"
            else:
                action, why = "conflict", "the user has a file with the same name"
        else:  # removed in the new version
            if not there:
                action, why = "same", "already gone"
            elif h == old_f[path]:
                action, why = "delete", "removed in the new version"
            else:
                action, why = "conflict", "removed in the new version, but the user changed it"
        plan.append({"path": path, "action": action, "why": why})
    return plan


def migration_notes(old_v, new_v):
    folder = os.path.join(PACKAGE, "migrations")
    if not os.path.isdir(folder):
        return []
    notes = [n for n in os.listdir(folder)
             if n.endswith(".md") and version_tuple(old_v) < version_tuple(n[:-3]) <= version_tuple(new_v)]
    return ["migrations/" + n for n in sorted(notes, key=lambda x: version_tuple(x[:-3]))]


def main():
    p = argparse.ArgumentParser(description="Updates the engine of a second brain.")
    p.add_argument("--vault", required=True)
    p.add_argument("--apply", action="store_true", help="Apply the plan (without it, only show it)")
    p.add_argument("--decisions", help="Decisions on conflicts (JSON): {\"path\": \"new\"|\"mine\"}")
    p.add_argument("--allow-dirty", action="store_true", help="Apply even with uncommitted changes")
    a = p.parse_args()

    vault = os.path.abspath(os.path.expanduser(a.vault))
    state_path = os.path.join(vault, "engine", "state.json")
    if not os.path.isfile(state_path):
        print("STOPPED: %s is not a second brain (no engine/state.json)." % vault, file=sys.stderr)
        return 2
    old = read_json(state_path)
    new = read_json(os.path.join(PACKAGE, "engine-manifest.json"))
    old_version = old.get("version", "0")
    if version_tuple(new["version"]) < version_tuple(old_version):
        print("STOPPED: the package (%s) is older than the installed version (%s)." % (new["version"], old_version),
              file=sys.stderr)
        return 2

    plan = make_plan(vault, old, new)
    decisions = read_json(a.decisions) if a.decisions else {}
    waiting = [x["path"] for x in plan if x["action"] == "conflict" and decisions.get(x["path"]) not in ("new", "mine")]
    counts = {}
    for x in plan:
        counts[x["action"]] = counts.get(x["action"], 0) + 1
    report = {
        "installed_version": old_version,
        "new_version": new["version"],
        "counts": counts,
        "changes": [x for x in plan if x["action"] != "same"],
        "waiting_for_decision": waiting,
        "migration_notes": migration_notes(old_version, new["version"]),
        "applied": False,
    }

    if not a.apply:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 1 if waiting else 0
    if waiting:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        print("STOPPED: there are conflicts without a decision; run again with decisions.json.", file=sys.stderr)
        return 1
    if shutil.which("git") and os.path.isdir(os.path.join(vault, ".git")) and not a.allow_dirty:
        r = subprocess.run(["git", "-C", vault, "status", "--porcelain"], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        if r.stdout.strip():
            print("STOPPED: the vault has uncommitted changes. Commit first (that is your way back), then run again.",
                  file=sys.stderr)
            return 3

    label = datetime.date.today().strftime("%Y%m%d")
    for x in plan:
        path, action = x["path"], x["action"]
        source, target = os.path.join(SOURCE, path), os.path.join(vault, path)
        take_new = action == "conflict" and decisions.get(path) == "new"
        if take_new and os.path.isfile(target):
            shutil.copy(target, target + ".mine-" + label)
        if action in ("replace", "add") or (take_new and os.path.isfile(source)):
            os.makedirs(os.path.dirname(target), exist_ok=True)
            shutil.copy(source, target)
        elif action == "delete" or take_new:
            if os.path.isfile(target):
                os.remove(target)
        # "mine" and "same": the file is left alone

    # The hook settings are rebuilt from the new template (your own hooks live in settings.local.json)
    write_settings(vault, old.get("python", "python"))

    # Always record the fingerprints of the new version: a file kept as "mine" is asked about again next time
    old.update(version=new["version"], updated=datetime.date.today().isoformat(), files=new["files"])
    write_json(state_path, old)
    report["applied"] = True
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
