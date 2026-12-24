---
name: "vault-capture"
description: "Use when the user wants to save something from the conversation to the vault or manage the session card, in any language: \"note: …\", \"save this to the vault\", \"close the session\", \"update the card\", \"continue where we left off\" (Turkish: \"not: …\", \"vault'a kaydet\", \"oturumu kapat\", \"kartı güncelle\", \"kaldığımız yerden devam\")."
---

# Capture from a conversation into the second brain

This skill saves things from a conversation to the vault. It loads by itself when Claude Code is opened in the vault folder; there the vault is the working folder. In a Claude desktop or claude.ai chat, ask the user for the path of the vault folder or find it among the connected folders.

## 1. Connect
- If you have no access to the vault folder, ask the user for it (reason: "to save this to your vault").
- If the computer cannot be reached, say that it has to be on, online and running the Claude desktop app; keep the text ready in the chat and write it later.
- Before writing, read `CLAUDE.md` and `engine/RULES.md` in the vault and take the rules from those files. Write in the user's language (`language` in `config.json`); field names and tag words stay in English.

## 2. Depending on the request

**"note: …"** → create `inbox/notes/YYYY-MM-DD-HHMM-short-name.md`, in the format of `inbox/notes/README.md`:
```
---
date: YYYY-MM-DD HH:MM
bucket: (optional label; leave empty if unsure)
status: raw
---
What the user said, in the user's own words.
(source: user, chat YYYY-MM-DD)
```
In Claude Code the source is `(source: user, session YYYY-MM-DD)`. No editing, summarising or comments.

**"save to the vault" / "close the session" / "update the card"** →
1. Write the card from rule 12 at the top of `workspace/last-session.md` (below the intro paragraph): `## YYYY-MM-DD HH:MM · topic · claude`, then **Done**, **Unfinished**, **Next step**, **Files**; at most 600 characters. If the file passes 3,000 characters, move the bottom cards to `workspace/archive/last-session-YYYY-MM.md`; do not delete them.
2. For each new fact, decision or rule the user stated in the conversation: a proposal file under `inbox/` (`proposed_by: claude`, `date`, `target: wiki/...`, `status: pending`), in the format of `inbox/README.md`.
3. To-dos that came up: one note in `inbox/notes/`, as a list.
4. Add one line at the end of `log.md` for what was written: `YYYY-MM-DD HH:MM | claude | <action> | <what was done>`. In Claude Code, commit your own files (rule 9).

**"continue where we left off"** → read only the top card in `workspace/last-session.md` and continue from "Next step".

## Rules
- Never write directly to `wiki/`; that is the librarian's. Everything from a conversation goes through `inbox/`.
- Write only what the user said or approved; do not record your own suggestions as the user's decisions.
- Ask the user in one sentence before writing something personal or sensitive, such as health.
- Never write passwords, tokens or keys; if you see one, `[REDACTED]`.
- When done, say in one sentence what you wrote and where.
