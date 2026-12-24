# UPDATE — update recipe for Claude

> When the user says "update" in their vault, Claude Code follows this. The file is always read from the package of the **new** version.

An update only replaces **engine** files (listed in `engine/state.json`: rules, librarian, tools, hook scripts). The user's files (wiki, raw, inbox, workspace, index.md, log.md, CLAUDE.md, config.json) are **never touched**. An engine file that the user changed is not overwritten without asking.

## How you work
- Talk to the user in their language (`language` in `config.json`), plainly; explain technical terms briefly.
- Never connect the vault to the template repo with git; the package is downloaded to a temporary folder.
- If a step fails, stop and explain.

## Step 1 — Is there a new version?
1. In the vault root read `repo` from `config.json` and the installed version from `engine/VERSION`.
2. Download the package: `git clone --depth 1 https://github.com/<repo>.git "<TEMP>/second-brain-package"`
3. If `VERSION` in the package equals the installed version: say "You are up to date (X.Y.Z)", delete the temporary folder and stop.
4. Read this file as it is in the package; from here on follow **that** recipe (it may be newer).

## Step 2 — Explain what changes and get approval
1. Read the sections after the installed version in the package's `CHANGELOG.md` and explain them to the user in 3–6 plain points.
2. Make the plan (writes nothing): `PY "<package>/update.py" --vault "<VAULT>"`
3. Summarise: how many files are replaced / added / deleted, how many conflicts, any migration notes. Get approval.

## Step 3 — Save point
If the vault has uncommitted changes, tell the user and save them: `git add -A` + `git commit -m "save before update"`. Note the hash of the current commit; it is the way back.

## Step 4 — Conflicts (if any)
For each `conflict` in the plan:
1. Show the difference: `git diff --no-index "<VAULT>/<path>" "<package>/vault/<path>"` (if the file was deleted, just say so).
2. Explain the user's change and the change in the new version in a sentence or two.
3. Ask: **"Take the new one"** (your copy is kept as `<path>.mine-DATE`) · **"Keep mine"** · **"Merge"** (I keep what you added and bring in the new part).
4. For "Merge", edit the file in the vault yourself (combine both changes), commit it, and record the decision `mine`.
5. Write the decisions to `<TEMP>/second-brain-decisions.json`: `{"tools/lint.py": "new", ".claude/agents/librarian.md": "mine"}`.

## Step 5 — Apply
`PY "<package>/update.py" --vault "<VAULT>" --apply --decisions "<TEMP>/second-brain-decisions.json"`
(Without conflicts, `--decisions` is not needed.) Exit 1: a decision is missing · 3: uncommitted changes (go back to Step 3).

## Step 6 — Migration notes
Read and apply each file in the `migration_notes` list of the output in order (folder `migrations/` in the package). If a step touches the user's notes, say what you will do first and get approval.

## Step 7 — Verify and save
1. `PY -I -X utf8 tools/health.py` → if there is an error, fix it or go back (below).
2. Add a line at the end of `log.md` (in the format of the file).
3. `git add -A` + `git commit -m "update: <old> → <new>"`.
4. Delete the temporary folder and the decisions file.
5. Tell the user: what changed (briefly), where any `.mine-…` copies are, and **"restart Claude Code"** (the hook settings were renewed).

## Going back
If something breaks and the user agrees, return to the save point from Step 3: `git reset --hard <hash>`. This deletes every change after that point; tell the user so clearly first.
