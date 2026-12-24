# Releasing a new version (for the developer)

1. Make the changes in `vault/`. If a change touches users' notes, write `migrations/<new-version>.md` (steps for Claude).
2. Raise the version number: `VERSION` and `vault/engine/VERSION` must be the same.
3. Add a section at the top of `CHANGELOG.md`: 3–6 plain points.
4. Keep `README.md` and `README.tr.md` in step: a change in one goes into the other.
5. `python dev/build_manifest.py` → renews `engine-manifest.json`.
6. Privacy: `python -I -X utf8 vault/tools/scan_secrets.py` and a search for personal names and paths must be clean.
7. Test: install the old version into a temporary folder with `install.py`, run the plan of the new package's `update.py`; change an engine file by hand and see that the conflict is asked about.
8. Merge into `main` (main is always the released version), tag `v<version>` and create a GitHub Release; notes = the CHANGELOG section.
