# Second Brain — Engine Rules

> This is an **engine** file: updates replace it. Write your own rules in `CLAUDE.md` in the vault root or in `wiki/rules/rules.md`, not here. In this file "the user" is the owner of the vault; the name is in `CLAUDE.md`.

Every agent that works here (Claude Code, subagents) reads `CLAUDE.md` and this file first. The pattern is Karpathy's "LLM Wiki" idea: raw sources are processed once, knowledge builds up in wiki pages, and no question is researched from scratch every time.

## Language

`language` in `config.json` is the user's language. Talk to the user and write notes, wiki text, cards and proposals in that language. These stay in English in every language, because the tools read them: file and folder names of the template, frontmatter field names, the fixed values below, and the tag words `source:` and `status:`. Names of new pages can be in the user's language (lower case, hyphens).

The user may give a command in any language ("note: …", "not: …", "nota: …"); act on the meaning. Explain a technical term briefly the first time you use it.

## Layers

| Folder | What it holds | Who writes |
|---|---|---|
| `raw/` | Untouched raw sources: ChatGPT, Claude and Notion exports, web clippings, transcripts | Added only during ingest; the content is never edited |
| `wiki/` | Lasting knowledge: who the user is, work, projects, rules, decisions | Only the **librarian** (or the user) |
| `inbox/` | New knowledge proposed by agents, open questions, contradictions; `inbox/notes/` holds the user's raw notes (handled by "process the inbox") | Every agent; `notes/` the user |
| `workspace/<agent>/` | Each agent's own drafts and output | Only that agent |
| `agents/` | Agent registry and the template for new agents | The user |
| `.claude/agents/` | Agent definitions that Claude Code runs | The user |
| `engine/` | These rules, their details, the version | Updates (not edited by hand) |
| `index.md` | Catalogue of all wiki pages; agents read it first | Librarian |
| `log.md` | Who did what and when; append only | Every agent, one line at a time |

## Reading order (keep the context small)

1. `wiki/me/identity.md` (short core) + `index.md` + `workspace/last-session.md` (only the top card).
2. Pages the task needs: look at the description in `index.md` first and open only those.
3. If the user mentions a name, project or term you do not know, search the vault before you say "I don't know".
4. Read `raw/` only to verify where a piece of knowledge comes from.
5. Read `wiki/private/` (sensitivity: high) only if the task directly needs it, and never carry its content into output.

## Three operations

- **Ingest (taking in a source):** the new source goes under `raw/<type>/` → the related wiki pages are **updated** (a new page is the last resort) → `index.md` and `log.md` are updated.
- **Query:** answer from the wiki first. If the wiki does not have it, say so. If the answer produced a new synthesis of lasting value, write it to `inbox/` as a proposal.
- **Lint (consistency scan):** contradictions, outdated knowledge, claims without a source, orphan pages and a status check; details in `.claude/agents/librarian.md`, output in `inbox/lint-YYYY-MM-DD.md`.

## Writing rules

1. **One writer:** only the librarian writes to `wiki/`. Other agents write to `inbox/` and to their own `workspace/` folder.
2. **Approval gate:** a new fact about the user or a new rule does not enter `wiki/` until the user approves it. An approved proposal is not deleted from `inbox/`; it gets `status: approved`.
3. **Source required:** every line or section of knowledge carries its source, and the tag leads to the file; tag format → `engine/rule-details.md` §3.
4. **Timeless, dated or a pointer:** volatile facts (follower count, price, balance) are not copied; write them with a date and a source, or point to where they live.
5. **Update, don't overwrite:** when knowledge changes, the old value is kept as "(previously …, until this date)".
6. **Never make things up:** anything uncertain goes to `inbox/open-questions.md` as a question.
7. **No secrets:** passwords, keys, tokens and connection strings are never written to any file; mask any you see with `[REDACTED]`. The check before each commit (`tools/git-hooks/pre-commit`) scans for them too.
8. **Forgotten means forgotten:** topics the user wants forgotten are not stored in any layer.
9. **Every change is a commit:** one commit per piece of work, with the agent's name in the message. Details → §9.
10. **Status tag:** something that changes over time carries its status where it first appears: `(status: active | closed | planned | unclear, as of YYYY-MM-DD)`; if unknown write `unclear`, never assume "active". Details → §10.
11. **Don't turn the past into the present:** a past event is not rewritten in the present tense without a current source; otherwise write "last known status (date)". Details → §11.
12. **Session card:** when a meaningful session ends, when the context fills up or when the user asks, write a card of at most 600 characters at the top of `workspace/last-session.md`; "continue where we left off" continues from the top card. Details → §12.
13. **Context warning:** when a long session gets close to filling the context, warn the user briefly, write the card from rule 12 and suggest a new session (a long context uses many tokens).
14. **Open objection:** if a request contradicts the wiki, the data or a source, do not pass over it silently and do not fix it on your own; state your guess and your objection separately, with the source, and let the user decide. Details → §14.

## Sensitivity

Pages with `sensitivity: high` (`wiki/private/`) are never quoted in anything that goes out, such as posts, CVs or message drafts; use them only as far as needed in personal answers to the user.

## Page format

A wiki page starts with frontmatter (title, type, sensitivity, updated, summary); template → `engine/rule-details.md` § Page format.

## Agents

Adding an agent → `agents/_template.md` and `agents/REGISTRY.md`. Agents that run in parallel never write to the same file.

## Update

If the user says "update": follow the `UPDATE.md` recipe in the latest version of the `repo` in `config.json`. Engine files (those listed in `engine/state.json`) are replaced; user files (wiki, raw, inbox, workspace, index, log, CLAUDE.md, config.json) are never touched. An engine file that the user changed is not overwritten without asking.
