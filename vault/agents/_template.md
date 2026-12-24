---
name: agent-name
description: One sentence on when to call this agent (the main session chooses by this).
tools: Read, Grep, Glob, Write, Edit
---
# <Agent name>

**Role:** One sentence.
**Reports to:** main session | <another agent>

## Before you start
1. Follow the rules in `CLAUDE.md` and `engine/RULES.md`.
2. Read: <the pages this agent reads>.

## Where you write
- Only `workspace/<agent-name>/`. A lasting lesson or new knowledge about the user → a proposal in `inbox/`.
- When the work is done, one line in `log.md`: `YYYY-MM-DD HH:MM | <agent-name> | <action> | <what was done>`.

## Hand-over
The format of the output and who receives it.
