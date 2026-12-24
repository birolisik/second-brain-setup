# Agent registry

The agents that work in this vault. New agent: copy `_template.md` → `.claude/agents/<name>.md` → add a line here. As the number grows, you can put subagents under a lead agent; that keeps the context of the main session small.

| Agent | Role | Reports to | Reads | Writes | State |
|---|---|---|---|---|---|
| librarian | Ingest (taking in sources), lint (consistency scan), applies approved proposals to the wiki | main session | everything | `wiki/`, `index.md`, `log.md` | defined |
