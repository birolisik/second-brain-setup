#!/usr/bin/env python3
"""Run before a release: writes the list of engine files in vault/ and their fingerprints to
engine-manifest.json. The version number comes from the VERSION file.

    python dev/build_manifest.py

Files that count as user files (never touched by an update) are listed in USER_FILES below;
everything else is engine.
"""
import fnmatch
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True
from install import SKIP, SOURCE, digest, write_json  # noqa: E402

USER_FILES = [
    "CLAUDE.md", "config.json", "index.md", "log.md", ".gitignore",
    "wiki/*", "raw/*", "inbox/*", "workspace/*", ".obsidian/*",
    "agents/REGISTRY.md", "engine/state.json",
    "tools/secret-allowlist.txt", "tools/backup/sensitive-allowlist.txt", "tools/backup/github-exclude.txt",
    "tools/backup/sensitive-words.txt",
    ".claude/settings.json", ".claude/settings.local.json",
]


def main():
    with open(os.path.join(ROOT, "VERSION"), encoding="utf-8") as f:
        version = f.read().strip()
    with open(os.path.join(SOURCE, "engine", "VERSION"), encoding="utf-8") as f:
        if f.read().strip() != version:
            sys.exit("ERROR: VERSION and vault/engine/VERSION differ.")
    files = {}
    for base, dirs, names in os.walk(SOURCE):
        dirs[:] = sorted(k for k in dirs if k not in SKIP)
        for name in sorted(names):
            path = os.path.relpath(os.path.join(base, name), SOURCE).replace(os.sep, "/")
            if name in SKIP or any(fnmatch.fnmatch(path, d) for d in USER_FILES):
                continue
            files[path] = digest(os.path.join(base, name))
    write_json(os.path.join(ROOT, "engine-manifest.json"), {"version": version, "files": files})
    print("engine-manifest.json: %s, %d engine files" % (version, len(files)))


if __name__ == "__main__":
    main()
