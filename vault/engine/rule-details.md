# Rule details

The full text of the longer rules in `engine/RULES.md`. The rule itself and its number stay in RULES.md; this file only has the details. It is part of the engine: updates replace it, it is not edited by hand.

When to read it: writing a source tag (§3), committing (§9), writing a status tag (§10), writing a summary of a person or a sentence about a status (§11), writing a session card (§12), objecting (§14), opening a new wiki page (Page format), adding an agent (Agents).

## §3

3. **Source required:** every line or section of knowledge carries its source, and the tag leads to the file:
   - A source with a file: date + the 6-character id at the end of the file name → `(source: chatgpt 2026-01-15 a1b2c3)`, `(source: user, chat 2026-01-16 d4e5f6)`.
   - Claude's memory: the date of the export file → `(source: Claude memory 2026-01-21)`.
   - A Claude Code conversation without a file: `(source: user, session 2026-01-22)`; "chat" is only for an exported chat that has a file.
   - A page clipped from the web: `(source: web 2026-01-26 143205)`; the last 6 digits are the time at the end of the file name.
   - Never write `(source: same)`; every line names its own source.
   - When lint finds an old or malformed tag, it asks for it to be fixed.

## §9

9. **Every change is a commit (details):** agents working in the same folder share git's staging area; a plain `git commit` also takes the files another agent has staged.
   - Commit only your own files: `git commit -- <path1> <path2> …` (for a new file, `git add <path>` first). Do not use a plain `git commit`, `git add -A` or `git add .`.
   - If `git add` fails (for example, a path in `.gitignore`), do not go on to the commit; check the staging area with `git status --short`, and if a file that is not yours is staged, take it out with `git restore --staged <path>`.
   - Do not try to commit files in `.gitignore` (for example `workspace/.update-check.json`).
   - After the commit, check with `git show --stat HEAD` that only your files went in. If another agent's file did, undo with `git reset --soft HEAD~1`, commit again with only your paths, and say so in the log line.
   - Agents that run in parallel never write to the same file; in the same folder, each commits this way. For code work use a separate git worktree (a separate working copy of the same repo).

## §10

10. **Status tag:** things that change over time (company, job, project, channel, account, person) carry their status where they first appear: `(status: active | closed | planned | unclear, as of YYYY-MM-DD)`. If the status is unknown, write `unclear` and add a question to `inbox/open-questions.md`; never assume "active".

## §11

11. **Don't turn the past into the present:** if the source does not say whether a past event ("founded, started, bought, worked at") has ended, the sentence is not turned into the present tense ("has, does, works at"). Use the present tense only with a current source; otherwise write "last known status (date)". If something is written as started, also write whether it ended, or turn that into a question. An agent that writes a summary of a person checks every present-tense sentence against this rule before handing it over.

## §12

12. **Session card:** when a meaningful session ends, when the context is about to fill up, or when the user says "close the session / update the card", the agent running the session writes a card at the top of `workspace/last-session.md`: heading `## YYYY-MM-DD HH:MM · topic · agent`, then **Done**, **Unfinished**, **Next step**, **Files**. A card is at most 600 characters; unfinished work lives in a file under `workspace/`, and the card only gives its path. When the file passes 3,000 characters, the bottom cards move to `workspace/archive/last-session-YYYY-MM.md`; they are not deleted. A card is not a source of knowledge: anything learned about the user and any new rule goes to `inbox/` as a proposal. "Continue where we left off" uses the top card.

## §14

14. **Open objection:** if the user's request or assumption contradicts something in the wiki, the data or a source, the agent does not pass over it silently and does not fix it on its own; it states the guess ("the user probably wants this") and the objection ("the source says that") separately, with the source; the user decides.

## Page format

```
---
title: Short name
type: me | career | project | channel | rule | decision | learning | knowledge | person | private
sensitivity: normal | high
updated: YYYY-MM-DD
review_on: YYYY-MM-DD   # only for type channel, project, career, person; "none" on a closed page
summary: one sentence, shown in index.md
---
# Title
The first sentence is the essence of the page.
```

**Review queue (`review_on`):** the next date to look at a page whose status changes over time (channel 30 days, project and career 60 days, person 90 days). `lint.py` lists pages whose date has come as "due for review". The librarian checks the status tags on the page; if nothing changed, only `review_on` moves to today + the interval (`updated` stays the same); if something did, the librarian asks the user or goes through an approved proposal. A closed page has `review_on: none`. On a new page the first value is the opening day + the interval.

## Agents

The organisation is in `agents/REGISTRY.md`. Adding an agent = copying `agents/_template.md` into `.claude/agents/` and adding a line to the registry. Agents that run in parallel never write to the same file; for code work each agent uses its own git worktree.
