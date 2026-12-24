# inbox/

Knowledge that agents propose for lasting memory waits here. One file per proposal:

```
---
proposed_by: agent-name
date: YYYY-MM-DD
target: wiki/... (which page)
status: pending | approved | rejected
---
The proposed knowledge, with its source.
```

When you approve, the librarian updates the target page and sets the status to `approved`; the proposal is not deleted. `open-questions.md` lists the questions for you. `notes/` holds your raw notes (handled by "process the inbox"; details in `notes/README.md`).

Pages clipped with the Obsidian Web Clipper wait in `web/`; the steps are in `web/README.md`.
