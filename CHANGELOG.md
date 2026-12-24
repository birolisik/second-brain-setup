# Changelog

Every version is described here in plain words. Claude summarises these sections for a user who says `update`.
Version number: `MAJOR.MINOR.PATCH` — patch: a fix · minor: a new feature · major: a change that needs a migration step touching the user's notes.

## 1.0.0 — 2026-12

First version.
- Layers: `raw/`, `wiki/`, `inbox/`, `workspace/`; one writer (the librarian) and an approval gate.
- Works in your language: the template files are in English, Claude talks and writes notes in the language you choose.
- Setup with one message (`INSTALL.md`): questions, Git/Python/Obsidian, personal starter pages.
- Tools: consistency scan (lint), health check, secret scan before each commit, backup, web clipper template.
- Hooks: session card at the start, reminder at the end, file lock for parallel sessions.
- Updates (`UPDATE.md`): only engine files are replaced; you are asked about files you changed.
