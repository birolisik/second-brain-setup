# raw/ — untouched sources

Files in this folder are not edited; new ones are only added during ingest. The librarian reads from here and summarises into the wiki; the raw file stays as it is.

Suggested subfolders (create them when you need them):

- `chatgpt/` — ChatGPT export; one file per conversation, with dates and titles in `_index.csv`.
- `claude/` — claude.ai export and Claude memory dump.
- `notion/` — Notion export.
- `web/` — clipped web pages processed from `inbox/web/` (with `_index.csv`).
- `import-ai/<app>/` — raw answers from other AIs (`tools/import-ai/README.md`).

Values such as passwords, keys and tokens are masked with `[REDACTED]` even in raw files (rule 7).
